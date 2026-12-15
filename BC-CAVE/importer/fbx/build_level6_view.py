"""Build a visual alignment preview of the verified Level 6 FBX files."""

import argparse
from base64 import b64encode
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from build_first_view import read_array
from export_level6 import nodes, properties
from mesh_clearance import measure_disjoint_surfaces


ROOT = Path(__file__).resolve().parent
DUCT_ID = "485888"
AXES = ("UpAxis", "UpAxisSign", "FrontAxis", "FrontAxisSign", "CoordAxis", "CoordAxisSign", "UnitScaleFactor")
EXPECTED_AXES = (2, 1, 1, -1, 0, 1, 30.48)
ZERO = (0, 0, 0)
ONE = (1, 1, 1)
FIXED_TRANSFORMS = {
    "RotationOrder": (0,), "InheritType": (0,), "RotationOffset": ZERO, "RotationPivot": ZERO,
    "ScalingOffset": ZERO, "ScalingPivot": ZERO, "PreRotation": ZERO, "PostRotation": ZERO,
    "GeometricTranslation": ZERO, "GeometricRotation": ZERO, "GeometricScaling": ONE,
}


def property_set(data, start, end):
    result = {}
    for label, _, _, a, b in nodes(data, start, end):
        if label == "Properties70":
            for tag, offset, length, _, _ in nodes(data, a, b):
                if tag == "P":
                    values = properties(data, offset, length)
                    result[values[0]] = tuple(values[4:])
    return result


def local_matrix(fields):
    for key, default in FIXED_TRANSFORMS.items():
        if fields.get(key, default) != default:
            raise ValueError(f"Unsupported FBX transform {key}: {fields[key]}")
    scale = fields.get("Lcl Scaling", ONE)
    if not np.allclose(scale, scale[0], rtol=0, atol=1e-10):
        raise ValueError(f"Unsupported nonuniform inheritance scale: {scale}")
    x, y, z = np.radians(fields.get("Lcl Rotation", ZERO))
    cx, cy, cz = np.cos([x, y, z])
    sx, sy, sz = np.sin([x, y, z])
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    result = np.eye(4)
    result[:3, :3] = (rz @ ry @ rx) * scale
    result[:3, 3] = fields.get("Lcl Translation", ZERO)
    return result


def mesh_points(data, a, b):
    arrays = {name: p for name, p, _, _, _ in nodes(data, a, b)}
    vertices = np.asarray(read_array(data, arrays["Vertices"], "d")).reshape(-1, 3)
    indices = np.asarray(read_array(data, arrays["PolygonVertexIndex"], "i")).reshape(-1, 3)
    if (indices[:, :2] < 0).any() or (indices[:, 2] >= 0).any():
        raise ValueError("Only triangle polygons are supported by the preview")
    indices[:, 2] = -indices[:, 2] - 1
    if (indices >= len(vertices)).any() or not np.isfinite(vertices).all():
        raise ValueError("Invalid FBX triangle coordinates")
    return vertices[indices.reshape(-1)]


def extract_layer(data, tracked_nodes):
    sections = {name: (a, b) for name, _, _, a, b in nodes(data, 27, len(data))}
    settings = property_set(data, *sections["GlobalSettings"])
    if tuple(settings[key][0] for key in AXES) != EXPECTED_AXES:
        raise ValueError("The source does not have the expected shared orientation and scale")
    metres_per_unit = settings["UnitScaleFactor"][0] / 100
    models, geometries = {}, {}
    for name, p, length, a, b in nodes(data, *sections["Objects"]):
        if name == "Geometry":
            geometries[properties(data, p, length)[0]] = mesh_points(data, a, b)
        elif name == "Model":
            model, _, kind, *_ = properties(data, p, length)
            if kind in ("Mesh", "Null"):
                models[model] = local_matrix(property_set(data, a, b))

    parents, instances = {}, {}
    for _, p, length, _, _ in nodes(data, *sections["Connections"]):
        kind, child, parent, *_ = properties(data, p, length)
        if kind != 'OO':
            continue
        if child in models:
            if child in parents or (parent and parent not in models):
                raise ValueError("Unexpected FBX model hierarchy")
            parents[child] = parent
        elif child in geometries and parent in models:
            if parent in instances:
                raise ValueError("Multiple geometry links for one FBX node")
            instances[parent] = child

    @cache
    def world(node):
        if not node:
            return np.eye(4)
        return world(parents[node]) @ models[node]

    parts, tracked_ranges = [], {}
    vertex_offset = 0
    for model, geometry in instances.items():
        transform = world(model)
        # FBX UnitScaleFactor is centimetres per source unit. Preserve one shared metre frame.
        points = (geometries[geometry] @ transform[:3, :3].T + transform[:3, 3]) * metres_per_unit
        parts.append(points)
        if model in tracked_nodes:
            tracked_ranges.setdefault(tracked_nodes[model], []).append((vertex_offset, len(points)))
        vertex_offset += len(points)
    return np.concatenate(parts), tracked_ranges, len(instances)


def nearest_framing(target, structure, framing_ranges):
    duct_min, duct_max = target.min(axis=0), target.max(axis=0)
    candidates = []
    for element_id, ranges in framing_ranges.items():
        points = np.concatenate([structure[start:start + count] for start, count in ranges])
        beam_min, beam_max = points.min(axis=0), points.max(axis=0)
        overlap_center = (np.maximum(duct_min, beam_min) + np.minimum(duct_max, beam_max)) / 2
        duct_point = np.clip(overlap_center, duct_min, duct_max)
        beam_point = np.clip(overlap_center, beam_min, beam_max)
        distance = float(np.linalg.norm(duct_point - beam_point))
        candidates.append((distance, int(element_id), duct_point, beam_point))
    return min(candidates, key=lambda candidate: candidate[:2])


def build(archive):
    verified = json.loads((ROOT / "level6-samples.json").read_text(encoding="utf-8"))["sources"]
    duct, = (row for row in verified["acmv"]["records"] if row["element_id"] == DUCT_ID)
    target_nodes = {int(node): DUCT_ID for node in duct["fbx_model_nodes"]}
    framing = {
        row["element_id"]: row for row in verified["structure"]["records"]
        if row["properties_raw"].get("Category Name") == "Structural Framing"
    }
    framing_nodes = {int(node): element for element, row in framing.items() for node in row["fbx_model_nodes"]}
    tracked = {"structure": framing_nodes, "acmv": target_nodes}
    layers = {}
    with ZipFile(archive) as zip_file:
        for name, source in verified.items():
            data = zip_file.read(source["source_entry"])
            if sha256(data).hexdigest() != source["sha256"]:
                raise ValueError(f"Source revision changed: {name}")
            points, ranges, count = extract_layer(data, tracked.get(name, {}))
            layers[name] = (points, ranges, count)

    minimum = np.min([points.min(axis=0) for points, _, _ in layers.values()], axis=0)
    maximum = np.max([points.max(axis=0) for points, _, _ in layers.values()], axis=0)
    origin = (minimum + maximum) / 2
    duct_points, duct_ranges_by_id, _ = layers["acmv"]
    duct_ranges = duct_ranges_by_id[DUCT_ID]
    if len(duct_ranges) != len(target_nodes):
        raise ValueError("Target mesh mapping does not match the verified sample")
    target = np.concatenate([duct_points[start:start + count] for start, count in duct_ranges])
    structure, framing_ranges, _ = layers["structure"]
    if framing_ranges.keys() != framing.keys() or sum(map(len, framing_ranges.values())) != len(framing_nodes):
        raise ValueError("The framing mesh mapping does not match the verified sample")
    box_gap, element, duct_point, framing_point = nearest_framing(target, structure, framing_ranges)
    element = str(element)
    surface_gap = None
    if box_gap > 0:
        beam = np.concatenate([structure[start:start + count] for start, count in framing_ranges[element]])
        surface_gap, duct_point, framing_point = measure_disjoint_surfaces(target, beam)
    payload = {
        "originMeters": origin.tolist(),
        "extentMeters": (maximum - minimum).tolist(),
        "duct": {"id": DUCT_ID, "properties": duct["properties_raw"], "center": (target.mean(axis=0) - origin).tolist(),
                 "extentMeters": np.ptp(target, axis=0).tolist(), "ranges": duct_ranges},
        "layers": {},
        "review": {"elementId": element, "label": framing[element]["labels"][0],
                   "framingCount": len(framing_ranges), "boxGapMeters": box_gap,
                   "surfaceGapMeters": surface_gap,
                   "points": [(duct_point - origin).tolist(), (framing_point - origin).tolist()],
                   "ranges": framing_ranges[element]},
    }
    for name, (points, _, instances) in layers.items():
        payload["layers"][name] = {
            "positions": b64encode((points - origin).astype("<f4").tobytes()).decode("ascii"),
            "triangles": len(points) // 3, "instances": instances,
            "boundsMeters": [points.min(axis=0).tolist(), points.max(axis=0).tolist()],
            "sha256": verified[name]["sha256"],
        }
        print(f"{name}: {instances} mesh instances, {len(points) // 3} triangles, "
              f"bounds m {points.min(axis=0).round(2)} to {points.max(axis=0).round(2)}")
    print(f"Target {DUCT_ID}: world-axis extents m {np.ptp(target, axis=0).round(3)}")
    print(f"Nearest Structural Framing bounding box: {element}; lower-bound gap {box_gap:.6f} m")
    if surface_gap is not None:
        print(f"Selected pair surface distance: {surface_gap:.6f} m")
    template = (ROOT / "level6-view.template.html").read_text(encoding="utf-8")
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    output = ROOT / "level6-view.html"
    output.write_text(template.replace("%%MODEL_DATA%%", encoded), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    build(parser.parse_args().archive)
