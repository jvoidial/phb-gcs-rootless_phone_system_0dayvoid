"""Bounded symbolic geometry catalog.

Shapes and ratios here are labels and formulas for the local symbolic model.
They are not physical measurements, not magic, not a portal, and not evidence
of consciousness.
"""

from __future__ import annotations

import math
from typing import Any

DISCLOSURE = (
    "Bounded symbolic geometry. Shapes, shadow triangles, and light ratios are "
    "labels and formulas for the local control model. They are not physical "
    "measurements, not magic, not a portal, and not evidence of consciousness."
)

GEOMETRIES: tuple[dict[str, Any], ...] = (
    {"id": "point", "title": "Point", "dimensions": 0, "family": "primitive",
     "summary": "A zero-dimensional anchor and threshold origin."},
    {"id": "line", "title": "Line", "dimensions": 1, "family": "primitive",
     "summary": "A one-dimensional span for timelines and decay curves."},
    {"id": "triangle", "title": "Triangle", "dimensions": 2, "family": "polygon",
     "summary": "Three sides and three angles; the shadow-triangle basis."},
    {"id": "rectangle", "title": "Rectangle", "dimensions": 2, "family": "polygon",
     "summary": "A four-sided frame for pages, tablets, and scan panels."},
    {"id": "circle", "title": "Circle", "dimensions": 2, "family": "curve",
     "summary": "A closed curve at fixed radius for cycles and resonance rings."},
    {"id": "spiral", "title": "Spiral", "dimensions": 2, "family": "curve",
     "summary": "A curve that turns while expanding or contracting."},
    {"id": "wave", "title": "Wave", "dimensions": 2, "family": "curve",
     "summary": "A repeating oscillation for symbolic resonance."},
    {"id": "arch", "title": "Arch", "dimensions": 3, "family": "architecture",
     "summary": "A curved load-bearing opening; a gate or temple entrance."},
    {"id": "tetrahedron", "title": "Tetrahedron", "dimensions": 3, "family": "platonic",
     "summary": "Four triangular faces; the minimal three-dimensional simplex."},
    {"id": "cube", "title": "Cube", "dimensions": 3, "family": "platonic",
     "summary": "Six square faces for voxel grids and bounded storage."},
    {"id": "octahedron", "title": "Octahedron", "dimensions": 3, "family": "platonic",
     "summary": "Eight triangular faces for paired-axis views."},
    {"id": "dodecahedron", "title": "Dodecahedron", "dimensions": 3, "family": "platonic",
     "summary": "Twelve pentagonal faces; a classical symbolic reference."},
    {"id": "icosahedron", "title": "Icosahedron", "dimensions": 3, "family": "platonic",
     "summary": "Twenty triangular faces for dense spherical approximations."},
    {"id": "sphere", "title": "Sphere", "dimensions": 3, "family": "curved",
     "summary": "A closed surface at fixed radius; the globe model."},
    {"id": "torus", "title": "Torus", "dimensions": 3, "family": "curved",
     "summary": "A ring surface used as a symbolic circulation model."},
)


def by_id(geometry_id: str) -> dict[str, Any] | None:
    key = str(geometry_id or "").strip().lower()
    for item in GEOMETRIES:
        if item["id"] == key:
            return dict(item)
    return None


def scan() -> dict[str, Any]:
    return {
        "disclosure": DISCLOSURE,
        "count": len(GEOMETRIES),
        "families": sorted({item["family"] for item in GEOMETRIES}),
        "geometries": [dict(item) for item in GEOMETRIES],
    }


def shadow_triangle(base: float = 1.0, height: float = 1.0) -> dict[str, Any]:
    """Return the symbolic right-triangle ratio for two positive sides."""
    try:
        b = max(1e-9, float(base))
        h = max(1e-9, float(height))
    except (TypeError, ValueError):
        b = h = 1.0
    hypotenuse = math.hypot(b, h)
    return {
        "disclosure": DISCLOSURE,
        "base": round(b, 6),
        "height": round(h, 6),
        "hypotenuse": round(hypotenuse, 6),
        "light_ratio": round(min(b, h) / max(b, h), 6),
        "angle_degrees": round(math.degrees(math.atan2(h, b)), 4),
    }


def text() -> str:
    lines = ["PHB symbolic geometry (bounded)", DISCLOSURE, ""]
    for item in GEOMETRIES:
        lines.append(
            f"- {item['title']} ({item['dimensions']}D, {item['family']}): {item['summary']}"
        )
    return "\n".join(lines)
