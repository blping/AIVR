"""Export the three verified BC CAVE Level 6 samples from their original ZIP."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile


SOURCES = {
    "architecture": "BC CAVE/01 ARCHI/BSSB-BC-ARC-LEVEL6.fbx",
    "structure": "BC CAVE/02 STRUCTURE/BSSB-BC-STR-LEVEL6.fbx",
    "acmv": "BC CAVE/03 MEP/ACMV/BSSB-BC-MEP-ACMV-LEVEL6.fbx",
}
FIELDS = (
    "Category Name", "Family Name", "Type Name", "IfcGUID", "Base Level",
    "Reference Level", "System Name", "System Classification", "Size",
    "Length", "Area", "Volume", "Structural Material",
)
SCALARS = {"Y": "h", "C": "?", "I": "i", "F": "f", "D": "d", "L": "q"}


def nodes(data, start, limit):
    while start + 13 <= limit:
        end, _, length, name_length = struct.unpack_from("<IIIB", data, start)
        if end == 0:
            return
        offset = start + 13 + name_length
        if not start < offset <= offset + length <= end <= limit:
            raise ValueError(f"Invalid FBX node at byte {start}")
        yield data[start + 13:offset].decode(), offset, length, offset + length, end
        start = end


def properties(data, start, length):
    end = start + length
    result = []
    while start < end:
        kind = chr(data[start])
        start += 1
        if kind in SCALARS:
            fmt = "<" + SCALARS[kind]
            result.append(struct.unpack_from(fmt, data, start)[0])
            start += struct.calcsize(fmt)
        elif kind in "SR":
            size, = struct.unpack_from("<I", data, start)
            start += 4
            raw = data[start:start + size]
            start += size
            if kind == "S":
                try:
                    raw = raw.decode("utf-8")
                except UnicodeDecodeError:
                    raw = raw.decode("cp1252")
            result.append(raw)
        elif kind in "fdlibc":
            _, _, size = struct.unpack_from("<III", data, start)
            start += 12 + size
            result.append(None)
        else:
            raise ValueError(f"Unknown FBX property type {kind!r}")
    if start != end:
        raise ValueError("FBX property list crossed the node boundary")
    return result


def extract(data, source):
    if not data.startswith(b"Kaydara FBX Binary") or struct.unpack_from("<I", data, 23)[0] != 7400:
        raise ValueError(f"Expected a binary FBX 7400 sample: {source}")
    sections = {name: (start, end) for name, _, _, start, end in nodes(data, 27, len(data))}
    references = {}
    for _, offset, length, start, end in nodes(data, *sections["References"]):
        reference = properties(data, offset, length)[0]
        for name, child_offset, child_length, _, _ in nodes(data, start, end):
            if name == "Object":
                references[reference] = properties(data, child_offset, child_length)[0]

    models, metadata, geometries = {}, {}, set()
    for name, offset, length, start, end in nodes(data, *sections["Objects"]):
        if name not in ("Model", "Geometry", "ObjectMetaData"):
            continue
        key, label, _, *extra = properties(data, offset, length)
        if name == "Geometry":
            geometries.add(key)
        elif name == "Model":
            label = label.split("\0", 1)[0]
            match = re.search(r"\[(\d+)\]", label)
            if match:
                models[key] = (match[1], label)
        else:
            fields = {}
            for child, _, _, child_start, child_end in nodes(data, start, end):
                if child == "Properties70":
                    for tag, p, size, _, _ in nodes(data, child_start, child_end):
                        if tag == "P":
                            values = properties(data, p, size)
                            if values[0] in FIELDS:
                                fields[values[0]] = values[-1]
            parent = references.get(extra[-1]) if extra else None
            metadata[key] = (parent, fields)

    def inherited_fields(key, seen):
        if key in seen:
            raise ValueError(f"Cyclic FBX metadata at {key}")
        parent, fields = metadata[key]
        if parent is None:
            return fields
        return {**inherited_fields(parent, seen | {key}), **fields}

    links = defaultdict(set)
    render_nodes = set()
    for _, offset, length, _, _ in nodes(data, *sections["Connections"]):
        kind, left, right, *_ = properties(data, offset, length)
        if kind != "OO":
            continue
        if left in geometries and right in models:
            render_nodes.add(right)
        if left in metadata and right in models:
            links[right].add(left)
        elif right in metadata and left in models:
            links[left].add(right)

    by_element = {}
    for model_node in sorted(render_nodes):
        element_id, label = models[model_node]
        row = by_element.setdefault(element_id, {"labels": set(), "nodes": [], "values": defaultdict(set)})
        row["labels"].add(label)
        row["nodes"].append(str(model_node))
        for key in links[model_node]:
            for name, value in inherited_fields(key, set()).items():
                if value is not None and value != "":
                    row["values"][name].add(str(value))

    records = []
    for element_id, row in sorted(by_element.items(), key=lambda entry: int(entry[0])):
        values = row["values"]
        records.append({
            "element_id": element_id,
            "labels": sorted(row["labels"]),
            "fbx_model_nodes": row["nodes"],
            "properties_raw": {name: next(iter(values[name])) for name in FIELDS if len(values[name]) == 1},
            "conflicts_raw": {name: sorted(values[name]) for name in FIELDS if len(values[name]) > 1},
        })
    return {
        "source_entry": source,
        "sha256": sha256(data).hexdigest(),
        "record_count": len(records),
        "category_count": sum("Category Name" in r["properties_raw"] for r in records),
        "records": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with ZipFile(args.archive) as archive:
        exports = {name: extract(archive.read(entry), entry) for name, entry in SOURCES.items()}
    result = {
        "scope": "BC CAVE Level 6, three FBX samples; model-local IDs; raw properties only",
        "geometry": "FBX render-node identity only; no measurements or alignment verified",
        "sources": exports,
    }
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    for name, record in exports.items():
        print(f"{name}: {record['record_count']} records, {record['category_count']} with category")


if __name__ == "__main__":
    main()
