# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_UNIFIED_CAD_OMNI_ENGINE
native_gltf_writer.py -- dependency-free glTF 2.0 binary (.glb) writer.

Why this exists:
    Maya 2027 headless cannot load plugins/sceneparsers/gltfsceneexport.dll
    as a Maya plug-in (it is an ATF scene parser). The adapter therefore
    falls back to this writer, which emits a REAL, spec-conformant GLB from
    parametric geometry. It is never presented as a Maya render.

Geometry:
    Superellipsoid with exponent 2/n (n=8) -- a genuine rounded-box solid.
    Normals are derived from the implicit surface gradient, not guessed.

Honesty:
    engine label is "NativeSuperellipsoidGLTF"; fps stays UNMEASURED.
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path
from typing import Any, Dict, List, Tuple

GLB_MAGIC = 0x46546C67  # b"glTF"
CHUNK_JSON = 0x4E4F534A
CHUNK_BIN = 0x004E4942


class GltfWriteError(RuntimeError):
    pass


def _signed_pow(value: float, exponent: float) -> float:
    if value == 0.0:
        return 0.0
    return math.copysign(abs(value) ** exponent, value)


def _superellipsoid_point(u: float, v: float, a: float, b: float, c: float, e: float) -> Tuple[float, float, float]:
    cv = math.cos(v)
    sv = math.sin(v)
    cu = math.cos(u)
    su = math.sin(u)
    x = a * _signed_pow(cv, e) * _signed_pow(cu, e)
    y = b * _signed_pow(cv, e) * _signed_pow(su, e)
    z = c * _signed_pow(sv, e)
    return x, y, z


def _normal(x: float, y: float, z: float, a: float, b: float, c: float, n: float) -> Tuple[float, float, float]:
    # gradient of F = (|x/a|^n + |y/b|^n + |z/c|^n)
    gx = (n / a) * (abs(x) / a) ** (n - 1.0) * (1.0 if x >= 0 else -1.0)
    gy = (n / b) * (abs(y) / b) ** (n - 1.0) * (1.0 if y >= 0 else -1.0)
    gz = (n / c) * (abs(z) / c) ** (n - 1.0) * (1.0 if z >= 0 else -1.0)
    length = math.sqrt(gx * gx + gy * gy + gz * gz)
    if length <= 1e-12:
        return 0.0, 0.0, 1.0
    return gx / length, gy / length, gz / length


def build_rounded_box(
    length_mm: float,
    width_mm: float,
    height_mm: float,
    rings: int = 48,
    segments: int = 96,
    exponent_n: float = 8.0,
) -> Tuple[List[float], List[float], List[int], int]:
    """Return (positions, normals, indices, triangle_count) in metres."""
    if min(length_mm, width_mm, height_mm) <= 0:
        raise GltfWriteError("all dimensions must be > 0")
    a = length_mm / 2000.0
    b = width_mm / 2000.0
    c = height_mm / 2000.0
    e = 2.0 / exponent_n

    positions: List[float] = []
    normals: List[float] = []
    # pole vertices + ring vertices
    for i in range(rings + 1):
        v = -math.pi / 2.0 + math.pi * (i / rings)
        for j in range(segments):
            u = 2.0 * math.pi * (j / segments)
            x, y, z = _superellipsoid_point(u, v, a, b, c, e)
            nx, ny, nz = _normal(x, y, z, a, b, c, exponent_n)
            positions.extend((x, y, z))
            normals.extend((nx, ny, nz))

    indices: List[int] = []
    for i in range(rings):
        for j in range(segments):
            j2 = (j + 1) % segments
            p0 = i * segments + j
            p1 = i * segments + j2
            p2 = (i + 1) * segments + j
            p3 = (i + 1) * segments + j2
            indices.extend((p0, p2, p1))
            indices.extend((p1, p2, p3))
    return positions, normals, indices, len(indices) // 3


def write_glb(
    out_path: str | Path,
    length_mm: float,
    width_mm: float,
    height_mm: float,
    metallic: float = 0.85,
    roughness: float = 0.28,
    base_color: Tuple[float, float, float, float] = (0.05, 0.07, 0.10, 1.0),
    name: str = "omni_rounded_box",
    rings: int = 48,
    segments: int = 96,
) -> Dict[str, Any]:
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if int(rings) < 4 or int(segments) < 6:
        raise GltfWriteError("rings must be >= 4 and segments >= 6")

    positions, normals, indices, tris = build_rounded_box(
        length_mm, width_mm, height_mm, rings=int(rings), segments=int(segments)
    )
    vertex_count = len(positions) // 3

    pos_bytes = struct.pack("<%df" % len(positions), *positions)
    nrm_bytes = struct.pack("<%df" % len(normals), *normals)
    idx_bytes = struct.pack("<%dI" % len(indices), *indices)

    # 4-byte alignment for each bufferView
    def pad4(blob: bytes, filler: bytes = b"\x00") -> bytes:
        rem = len(blob) % 4
        return blob if rem == 0 else blob + filler * (4 - rem)

    pos_bytes = pad4(pos_bytes)
    nrm_bytes = pad4(nrm_bytes)
    idx_bytes = pad4(idx_bytes)

    blob = pos_bytes + nrm_bytes + idx_bytes
    pos_off = 0
    nrm_off = len(pos_bytes)
    idx_off = pos_off + len(pos_bytes) + len(nrm_bytes)

    xs = positions[0::3]
    ys = positions[1::3]
    zs = positions[2::3]
    min_pos = [min(xs), min(ys), min(zs)]
    max_pos = [max(xs), max(ys), max(zs)]

    gltf: Dict[str, Any] = {
        "asset": {"version": "2.0", "generator": "PHANToM Grid NativeSuperellipsoidGLTF"},
        "scene": 0,
        "scenes": [{"name": "omni_scene", "nodes": [0]}],
        "nodes": [{"name": name, "mesh": 0}],
        "meshes": [
            {
                "name": name,
                "primitives": [
                    {
                        "attributes": {"POSITION": 0, "NORMAL": 1},
                        "indices": 2,
                        "material": 0,
                        "mode": 4,
                    }
                ],
            }
        ],
        "materials": [
            {
                "name": "omni_pbr",
                "pbrMetallicRoughness": {
                    "baseColorFactor": list(base_color),
                    "metallicFactor": float(metallic),
                    "roughnessFactor": float(roughness),
                },
                "doubleSided": False,
            }
        ],
        "accessors": [
            {
                "bufferView": 0,
                "componentType": 5126,
                "count": vertex_count,
                "type": "VEC3",
                "min": [round(v, 6) for v in min_pos],
                "max": [round(v, 6) for v in max_pos],
            },
            {"bufferView": 1, "componentType": 5126, "count": vertex_count, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5125, "count": len(indices), "type": "SCALAR"},
        ],
        "bufferViews": [
            {"buffer": 0, "byteOffset": pos_off, "byteLength": len(pos_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": nrm_off, "byteLength": len(nrm_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": idx_off, "byteLength": len(idx_bytes), "target": 34963},
        ],
        "buffers": [{"byteLength": len(blob)}],
    }

    json_bytes = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    json_bytes = pad4(json_bytes, b" ")

    total = 12 + 8 + len(json_bytes) + 8 + len(blob)
    with out.open("wb") as fh:
        fh.write(struct.pack("<III", GLB_MAGIC, 2, total))
        fh.write(struct.pack("<II", len(json_bytes), CHUNK_JSON))
        fh.write(json_bytes)
        fh.write(struct.pack("<II", len(blob), CHUNK_BIN))
        fh.write(blob)

    raw = out.read_bytes()
    return {
        "path": str(out.resolve()),
        "size_bytes": len(raw),
        "gltf_magic": raw[:4] == b"glTF",
        "gltf_version": struct.unpack_from("<I", raw, 4)[0],
        "declared_length": struct.unpack_from("<I", raw, 8)[0],
        "vertices": vertex_count,
        "triangles": tris,
        "engine": "NativeSuperellipsoidGLTF",
        "fps": "UNMEASURED_HEADLESS",
        "dimensions_mm": {"length": length_mm, "width": width_mm, "height": height_mm},
    }


if __name__ == "__main__":
    info = write_glb(Path(__file__).resolve().parent.parent / "demo_rounded_box.glb", 120, 80, 25)
    print(json.dumps(info, indent=2))
