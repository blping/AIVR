"""Convert FBX files into aligned glTF scenes, grouped by their source folders."""

import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import struct
import sys
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "importer" / "fbx"))
from build_level6_view import extract_layer, nodes, properties

INITIAL = ("Architecture", "Structure", "Ventilation")
FLOOR_IN_PATH = re.compile(r"(?:LEVEL|L)[ _-]?(\d+)", re.IGNORECASE)
FOLDER_LAYERS = {
    "architecture": ("Architecture", [0.73, 0.76, 0.81]), "archi": ("Architecture", [0.73, 0.76, 0.81]),
    "structure": ("Structure", [0.46, 0.60, 0.79]), "structural": ("Structure", [0.46, 0.60, 0.79]),
    "acmv": ("Ventilation", [0.20, 0.85, 0.66]), "ventilation": ("Ventilation", [0.20, 0.85, 0.66]),
    "ele&elv": ("Electrical", [0.96, 0.69, 0.28]), "electrical": ("Electrical", [0.96, 0.69, 0.28]),
    "cw": ("Cold water", [0.36, 0.69, 1]), "cold water": ("Cold water", [0.36, 0.69, 1]),
    "fp": ("Fire protection", [0.94, 0.40, 0.39]), "fire protection": ("Fire protection", [0.94, 0.40, 0.39]),
    "rwht": ("Rainwater harvesting", [0.54, 0.68, 0.93]), "sn": ("Sanitary", [0.63, 0.71, 0.44]),
    "awcs": ("AWCS", [0.69, 0.51, 0.84]), "rwdp": ("Rainwater downpipes", [0.54, 0.84, 0.94]),
    "facade": ("Facade", [0.61, 0.74, 0.83]), "landscape": ("Landscape", [0.43, 0.67, 0.38]),
}
DEFAULT_COLOR = [0.67, 0.70, 0.74]


def object_labels(data):
    a,b = next((a,b) for name, _, _, a,b in nodes(data, 27, len(data)) if name == "Objects")
    ids, labels = {}, {}
    for name, p, size, _, _ in nodes(data, a, b):
        if name != "Model":
            continue
        node, label, kind = properties(data, p, size)
        if kind != "Mesh":
            continue
        label = label.split("\0", 1)[0]
        match = re.search(r"\[(\d+)\]", label)
        element = match[1] if match else f"node-{node}"
        ids[node] = element
        labels.setdefault(element, label)
    return ids, labels


def write_glb(path, points, ranges, labels, color):
    binary = bytearray()
    doc = {"asset": {"version": "2.0", "generator": "BC CAVE"}, "scene": 0,
           "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [],
           "extensionsUsed": ["KHR_materials_unlit"], "materials": [{"doubleSided": True,
               "extensions": {"KHR_materials_unlit": {}},
               "pbrMetallicRoughness": {"baseColorFactor": [*color, 1], "metallicFactor": 0}}]}

    def accessor(values, component, kind, target):
        binary.extend(b"\0" * (-len(binary) % 4))
        view = len(doc["bufferViews"])
        content = values.tobytes()
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(content), "target": target})
        binary.extend(content)
        result = {"bufferView": view, "componentType": component, "count": len(values), "type": kind}
        if kind == "VEC3":
            result.update(min=values.min(axis=0).tolist(), max=values.max(axis=0).tolist())
        doc["accessors"].append(result)
        return len(doc["accessors"]) - 1

    for element, parts in ranges.items():
        faces = np.concatenate([points[start:start + count] for start, count in parts])
        # Each element has a local vertex buffer. Keep the element identity and avoid repeating shared vertices.
        vertices, indices = np.unique(faces, axis=0, return_inverse=True)
        large = len(vertices) > 65535
        positions = accessor(vertices.astype("<f4"), 5126, "VEC3", 34962)
        index = accessor(indices.astype("<u4" if large else "<u2"), 5125 if large else 5123, "SCALAR", 34963)
        node = len(doc["nodes"])
        doc["scenes"][0]["nodes"].append(node)
        doc["nodes"].append({"name": labels[element], "mesh": node, "extras": {"elementId": element}})
        doc["meshes"].append({"primitives": [{"attributes": {"POSITION": positions}, "indices": index, "material": 0}]})

    binary.extend(b"\0" * (-len(binary) % 4))
    doc["buffers"] = [{"byteLength": len(binary)}]
    metadata = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    metadata += b" " * (-len(metadata) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(metadata) + len(binary)) +
                     struct.pack("<I4s", len(metadata), b"JSON") + metadata +
                     struct.pack("<I4s", len(binary), b"BIN\0") + binary)


def iter_fbx_sources(source):
    """Yield (relative entry name, bytes) from an FBX, directory, or ZIP bundle."""
    source = Path(source)
    if source.is_dir():
        for path in sorted(source.rglob("*")):
            if path.is_file() and path.suffix.lower() == ".fbx":
                yield path.relative_to(source).as_posix(), path.read_bytes()
    elif source.is_file() and source.suffix.lower() == ".fbx":
        yield source.name, source.read_bytes()
    elif source.is_file():
        with ZipFile(source) as bundle:
            for entry in sorted(bundle.namelist()):
                if entry.lower().endswith(".fbx"):
                    yield PurePosixPath(entry).as_posix(), bundle.read(entry)
    else:
        raise FileNotFoundError(f"FBX source does not exist: {source}")


def identify_floor_layer(entry):
    """Classify an FBX from its source folder; use a floor tag only when present."""
    relative = PurePosixPath(entry)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"FBX path must stay inside its source folder: {entry}")

    category_folder = relative.parent.name or "Models"
    normalized_folder = re.sub(r"^\d+\s*", "", category_folder).strip().casefold()
    name, color = FOLDER_LAYERS.get(normalized_folder, (category_folder, DEFAULT_COLOR))

    # Some exports encode the floor in the filename. Folder classification remains
    # authoritative, so arbitrary FBX names are accepted without a discipline code.
    floor_match = FLOOR_IN_PATH.search(entry)
    floor_number = int(floor_match.group(1)) if floor_match else 0
    floor = f"L{floor_number:02d}" if floor_number else "Building"
    checksum_id = sha256(entry.encode("utf-8")).hexdigest()[:10]
    stem = PurePosixPath(entry).stem
    slug = re.sub(r"[^a-z0-9]+", "-", f"{category_folder}-{stem}".casefold()).strip("-") or "model"
    return {"floor": floor, "floorNumber": floor_number,
            "name": f"{name} · {stem}", "category": name, "code": normalized_folder,
            "color": color, "id": f"{slug}-{checksum_id}"}


def output_model_path(output, entry, checksum):
    """Mirror the FBX's source subfolders under models/ and create them as needed."""
    relative = PurePosixPath(entry)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"FBX path must stay inside its source folder: {entry}")
    target = output / "models" / Path(*relative.parts)
    return target.with_name(f"{target.stem}-{checksum[:12]}.glb")


def make_viewpoints(minimum, maximum):
    """Create overview and eye-height views that fit the supplied Y-up bounds."""
    center = (minimum + maximum) / 2
    extent = maximum - minimum
    direction = np.array([1.0, 0.85, 1.25])
    direction /= np.linalg.norm(direction)
    radius = max(float(np.linalg.norm(extent)) / 2, 1.0)
    distance = radius / np.sin(np.radians(25)) * 1.08
    overview_position = center + direction * distance

    walkthrough_position = center.copy()
    walkthrough_position[1] = minimum[1] + min(1.65, max(float(extent[1]) * 0.25, 1.0))
    forward_distance = max(min(float(extent[0]), float(extent[2])) * 0.08, 3.0)
    walkthrough_target = walkthrough_position + np.array([forward_distance, 0.0, 0.0])
    return {
        "overview": {"position": overview_position.tolist(), "target": center.tolist()},
        "walkthrough": {"position": walkthrough_position.tolist(), "target": walkthrough_target.tolist()},
    }


def build(source, output):
    source, output = Path(source), Path(output)
    output.mkdir(parents=True, exist_ok=True)
    descriptors = []
    seen = set()
    source_minimum = None
    source_maximum = None

    # Pass one validates every FBX and measures their shared source-coordinate bounds.
    for entry, data in iter_fbx_sources(source):
        identity = identify_floor_layer(entry)
        key = (identity["floor"], identity["id"])
        if key in seen:
            raise ValueError(f"More than one FBX maps to {key[0]} / {identity['name']}: {entry}")
        seen.add(key)
        checksum = sha256(data).hexdigest()
        ids, _ = object_labels(data)
        points, ranges, _ = extract_layer(data, ids)
        if not len(points) or sum(count for parts in ranges.values() for _, count in parts) != len(points):
            raise ValueError(f"Unmapped or empty triangle data in {entry}")
        minimum, maximum = points.min(axis=0), points.max(axis=0)
        source_minimum = minimum if source_minimum is None else np.minimum(source_minimum, minimum)
        source_maximum = maximum if source_maximum is None else np.maximum(source_maximum, maximum)
        descriptors.append({**identity, "entry": entry, "sha256": checksum})

    if not descriptors:
        raise ValueError("No FBX files were found in the source.")

    # One origin calculated from every source keeps all exports aligned.
    origin = (source_minimum + source_maximum) / 2
    floors = {}
    building_minimum = None
    building_maximum = None
    by_entry = {item["entry"]: item for item in descriptors}
    version_seed = bytearray(b"bc-cave-multifloor-glb-v2\0")

    # Pass two writes each FBX with the common origin and mirrors its source folder.
    for entry, data in iter_fbx_sources(source):
        item = by_entry.get(entry)
        if item is None:
            continue
        checksum = sha256(data).hexdigest()
        if checksum != item["sha256"]:
            raise ValueError(f"Source changed between conversion passes: {entry}")
        ids, labels = object_labels(data)
        points, ranges, instances = extract_layer(data, ids)
        if sum(count for parts in ranges.values() for _, count in parts) != len(points):
            raise ValueError(f"Unmapped triangles in {entry}")

        converted = (points - origin)[:, [0, 2, 1]] * [1, 1, -1]
        floor_minimum, floor_maximum = converted.min(axis=0), converted.max(axis=0)
        building_minimum = floor_minimum if building_minimum is None else np.minimum(building_minimum, floor_minimum)
        building_maximum = floor_maximum if building_maximum is None else np.maximum(building_maximum, floor_maximum)

        model_path = output_model_path(output, entry, checksum)
        model_path.parent.mkdir(parents=True, exist_ok=True)
        write_glb(model_path, converted, ranges, labels, item["color"])
        model_url = model_path.relative_to(output).as_posix()
        layer = {"id": item["id"], "name": item["name"], "category": item["category"], "url": model_url,
                 "initial": item["category"] in INITIAL,
                 "elements": len(ranges), "triangles": len(points) // 3,
                 "bytes": model_path.stat().st_size,
                 "sha256": sha256(model_path.read_bytes()).hexdigest(),
                 "bounds": [floor_minimum.tolist(), floor_maximum.tolist()]}
        floor = floors.setdefault(item["floor"], {"floorNumber": item["floorNumber"],
                                                   "layers": [], "sources": {}})
        floor["layers"].append(layer)
        floor["sources"][item["id"]] = {"entry": entry, "sha256": checksum,
                                         "folder": PurePosixPath(entry).parent.as_posix()}
        version_seed.extend(f"{item['floor']}:{item['id']}:{checksum}\0".encode())
        print(f"{item['floor']} {item['name']}: {len(ranges)} elements, {instances} FBX instances, "
              f"{model_path.stat().st_size:,} bytes -> {model_url}")

    floors = dict(sorted(floors.items(), key=lambda pair: pair[1]["floorNumber"]))
    coordinates = {"unit": "metre", "up": "Y", "handedness": "right",
                   "sourceOriginFbxZUpMetres": origin.tolist()}
    building_viewpoints = make_viewpoints(building_minimum, building_maximum)
    floor_index = []
    floor_documents = {}

    for floor_id, floor_data in floors.items():
        floor_data["layers"].sort(key=lambda layer: (layer["category"].casefold(), layer["name"].casefold()))
        if not any(layer["category"] in INITIAL for layer in floor_data["layers"]):
            floor_data["layers"][0]["initial"] = True
        layer_bounds = np.array([layer["bounds"] for layer in floor_data["layers"]])
        floor_minimum = layer_bounds[:, 0, :].min(axis=0)
        floor_maximum = layer_bounds[:, 1, :].max(axis=0)
        document = {
            "schemaVersion": 1,
            "revision": sha256("".join(value["sha256"] for value in floor_data["layers"]).encode()).hexdigest()[:16],
            "floor": floor_id,
            "coordinates": coordinates,
            "viewpoints": make_viewpoints(floor_minimum, floor_maximum),
            "buildingViewpoints": building_viewpoints,
            "buildingBounds": [building_minimum.tolist(), building_maximum.tolist()],
            "layers": floor_data["layers"],
            "sources": floor_data["sources"],
        }
        floor_documents[floor_id] = document
        floor_dir = output / "floors" / floor_id
        floor_dir.mkdir(parents=True, exist_ok=True)
        floor_document = {**document,
                          "layers": [{**layer, "url": f"../../{layer['url']}"}
                                     for layer in floor_data["layers"]]}
        (floor_dir / "scene.json").write_text(json.dumps(floor_document, indent=2) + "\n", encoding="utf-8")
        floor_index.append({"id": floor_id, "manifest": f"floors/{floor_id}/scene.json"})

    default_floor = next(iter(floor_documents))
    default_document = floor_documents[default_floor]
    root_document = {
        **default_document,
        "defaultFloor": default_floor,
        "floors": floor_index,
        "buildingViewpoints": building_viewpoints,
        "buildingBounds": [building_minimum.tolist(), building_maximum.tolist()],
        "coordinates": coordinates,
        "revision": sha256(version_seed).hexdigest()[:16],
    }
    (output / "scene.json").write_text(json.dumps(root_document, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="FBX file, directory, or ZIP bundle")
    parser.add_argument("--output", type=Path, default=ROOT / "web-viewer" / "scene")
    args = parser.parse_args()
    build(args.source, args.output)
