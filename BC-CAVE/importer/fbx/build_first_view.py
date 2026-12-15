"""Build the standalone viewer for the verified BC CAVE duct sample."""

from hashlib import sha256
import json
import math
from pathlib import Path
import struct
import sys
from zipfile import ZipFile
import zlib

from export_level6 import nodes, properties


ROOT = Path(__file__).resolve().parent
TARGET = "485888"


def read_array(data, offset, kind):
    if data[offset:offset + 1] != kind.encode():
        raise ValueError(f"Unexpected FBX array type at {offset}")
    count, encoding, size = struct.unpack_from("<III", data, offset + 1)
    payload = data[offset + 13:offset + 13 + size]
    if encoding == 1:
        payload = zlib.decompress(payload)
    elif encoding != 0:
        raise ValueError(f"Unsupported FBX array encoding {encoding}")
    return struct.unpack(f"<{count}{kind}", payload)


def load_mesh(data, instance):
    sections = {name: (a, b) for name, _, _, a, b in nodes(data, 27, len(data))}
    connected = {
        source for _, p, size, _, _ in nodes(data, *sections["Connections"])
        for kind, source, target, *_ in (properties(data, p, size),)
        if kind == "OO" and target == instance
    }
    geometry, = (
        (a, b) for name, p, size, a, b in nodes(data, *sections["Objects"])
        if name == "Geometry" and properties(data, p, size)[0] in connected
    )
    arrays = {name: p for name, p, _, _, _ in nodes(data, *geometry)}
    vertices = read_array(data, arrays["Vertices"], "d")
    if len(vertices) % 3:
        raise ValueError("Incomplete FBX vertex coordinates")
    points = [vertices[index:index + 3] for index in range(0, len(vertices), 3)]
    if not points or not all(math.isfinite(value) for point in points for value in point):
        raise ValueError("Missing or non-finite FBX vertices")
    triangles = []
    polygon = []
    for entry in read_array(data, arrays["PolygonVertexIndex"], "i"):
        index = entry if entry >= 0 else -entry - 1
        if index >= len(points):
            raise ValueError("FBX polygon references a missing vertex")
        polygon.append(index)
        if entry < 0:
            if len(polygon) != 3:
                raise ValueError("The duct sample is expected to contain triangles")
            triangles.append(polygon)
            polygon = []
    if polygon or not triangles:
        raise ValueError("Incomplete FBX polygons")
    # Centre the isolated part for inspection. Its original world position is not displayed here.
    centre = [(max(axis) + min(axis)) / 2 for axis in zip(*points)]
    points = [[value - midpoint for value, midpoint in zip(point, centre)] for point in points]
    return {"points": points, "triangles": triangles}


def main(archive):
    sample = json.loads((ROOT / "level6-samples.json").read_text(encoding="utf-8"))["sources"]["acmv"]
    record, = (row for row in sample["records"] if row["element_id"] == TARGET)
    instance, = record["fbx_model_nodes"]
    with ZipFile(archive) as zip_file:
        fbx = zip_file.read(sample["source_entry"])
    if sha256(fbx).hexdigest() != sample["sha256"]:
        raise ValueError("The source FBX differs from the verified Level 6 sample")
    payload = {
        **load_mesh(fbx, int(instance)),
        "id": TARGET,
        "file": Path(sample["source_entry"]).name,
        "sha256": sample["sha256"],
        "properties": record["properties_raw"],
    }
    template = (ROOT / "first-view.template.html").read_text(encoding="utf-8")
    encoded = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    output = ROOT / "first-view.html"
    output.write_text(template.replace("%%DUCT_DATA%%", encoded), encoding="utf-8")
    print(f"{output.name}: FBX node {instance}, {len(payload['points'])} vertices, {len(payload['triangles'])} triangles")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
