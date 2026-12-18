"""
Sacred Geometry Renderer
========================
Complete sacred geometry rendering engine with mathematically exact constructions.

Produces: Seed of Life, Flower of Life, Fruit of Life, Metatron's Cube,
Sri Yantra, Tree of Life, Platonic Solids (2D projections), Golden Spiral,
and composite glyph sequences.

Output formats:
    - SVG (manual string generation, no external deps required)
    - Matplotlib figure -> PIL Image

All constructions use exact trigonometric mathematics with symbolic constants
where appropriate (phi, sqrt(3), etc.).

(c) CP8/CP9 Sacred Geometry Transformer System
"""

from __future__ import annotations

import math
import io
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Optional, Union, Any
from pathlib import Path

# Optional dependencies with graceful fallback
try:
    import matplotlib
    matplotlib.use("Agg")  # Non-interactive backend
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyArrowPatch, Arc, Polygon, Wedge
    from matplotlib.lines import Line2D
    import matplotlib.patheffects as pe
    _HAS_MPL = True
except ImportError:
    _HAS_MPL = False

try:
    import numpy as np
    _HAS_NUMPY = True
except ImportError:
    _HAS_NUMPY = False

try:
    from PIL import Image, ImageDraw, ImageFont
    _HAS_PIL = True
except ImportError:
    _HAS_PIL = False


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
PHI: float = (1 + math.sqrt(5)) / 2  # Golden ratio
SQRT3: float = math.sqrt(3)
SQRT2: float = math.sqrt(2)
SQRT5: float = math.sqrt(5)

# Sephirot positions for Tree of Life (relative coordinates)
SEPHIROT_POSITIONS: List[Tuple[float, float]] = [
    (0.0, 4.0),    # 1 - Kether (Crown)
    (-1.5, 3.0),   # 2 - Chokmah (Wisdom)
    (1.5, 3.0),    # 3 - Binah (Understanding)
    (-2.0, 1.5),   # 4 - Chesed (Mercy)
    (2.0, 1.5),    # 5 - Geburah (Severity)
    (0.0, 2.25),   # 6 - Tiphareth (Beauty)
    (-2.0, 0.0),   # 7 - Netzach (Victory)
    (2.0, 0.0),    # 8 - Hod (Splendor)
    (0.0, 0.75),   # 9 - Yesod (Foundation)
    (0.0, -0.75),  # 10 - Malkuth (Kingdom)
]

# Tree of Life paths (connections between Sephirot, 0-indexed)
TREE_PATHS: List[Tuple[int, int]] = [
    # Vertical pillars
    (0, 1), (1, 3), (3, 6), (6, 8), (8, 9),
    (0, 2), (2, 4), (4, 7), (7, 8),
    (0, 5), (5, 8),
    # Cross connections
    (1, 2), (3, 4), (6, 7),
    (1, 4), (2, 3), (4, 6), (3, 7),
    (5, 6), (5, 7),
    (4, 8), (3, 8),
]

SEPHIROT_NAMES = [
    "Kether", "Chokmah", "Binah", "Chesed", "Geburah",
    "Tiphareth", "Netzach", "Hod", "Yesod", "Malkuth"
]


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class CircleDef:
    """Definition of a circle in the construction."""
    cx: float
    cy: float
    r: float
    stroke: str = "#4A90D9"
    stroke_width: float = 1.5
    fill: str = "none"
    opacity: float = 1.0
    label: str = ""

    @property
    def center(self) -> Tuple[float, float]:
        return (self.cx, self.cy)

    def point_on(self, angle_rad: float) -> Tuple[float, float]:
        """Return a point on the circle at given angle."""
        return (
            self.cx + self.r * math.cos(angle_rad),
            self.cy + self.r * math.sin(angle_rad)
        )


@dataclass
class LineDef:
    """Definition of a line segment in the construction."""
    x1: float
    y1: float
    x2: float
    y2: float
    stroke: str = "#4A90D9"
    stroke_width: float = 1.0
    opacity: float = 0.7

    @property
    def length(self) -> float:
        return math.hypot(self.x2 - self.x1, self.y2 - self.y1)


@dataclass
class TriangleDef:
    """Definition of a triangle."""
    p1: Tuple[float, float]
    p2: Tuple[float, float]
    p3: Tuple[float, float]
    stroke: str = "#4A90D9"
    fill: str = "none"
    opacity: float = 0.5


@dataclass
class TextDef:
    """Definition of a text label."""
    x: float
    y: float
    text: str
    fill: str = "#333333"
    font_size: int = 12
    anchor: str = "middle"
    opacity: float = 1.0


@dataclass
class Construction:
    """Holds all geometric elements for a construction."""
    circles: List[CircleDef] = field(default_factory=list)
    lines: List[LineDef] = field(default_factory=list)
    triangles: List[TriangleDef] = field(default_factory=list)
    texts: List[TextDef] = field(default_factory=list)
    arcs: List[Dict[str, Any]] = field(default_factory=list)  # For golden spiral

    def clear(self) -> None:
        self.circles.clear()
        self.lines.clear()
        self.triangles.clear()
        self.texts.clear()
        self.arcs.clear()

    def add_circle(self, cx: float, cy: float, r: float, **kwargs) -> None:
        self.circles.append(CircleDef(cx, cy, r, **kwargs))

    def add_line(self, x1: float, y1: float, x2: float, y2: float, **kwargs) -> None:
        self.lines.append(LineDef(x1, y1, x2, y2, **kwargs))

    def add_triangle(self, p1, p2, p3, **kwargs) -> None:
        self.triangles.append(TriangleDef(p1, p2, p3, **kwargs))

    def add_text(self, x: float, y: float, text: str, **kwargs) -> None:
        self.texts.append(TextDef(x, y, text, **kwargs))


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _hex_points(cx: float, cy: float, r: float) -> List[Tuple[float, float]]:
    """Return 6 points on a regular hexagon centered at (cx, cy) with circumradius r."""
    points = []
    for i in range(6):
        angle = math.pi / 3 * i - math.pi / 6  # Start at top
        points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    return points


def _circle_intersections(
    c1x: float, c1y: float, r1: float,
    c2x: float, c2y: float, r2: float
) -> List[Tuple[float, float]]:
    """Return intersection points of two circles (0, 1, or 2 points)."""
    dx = c2x - c1x
    dy = c2y - c1y
    d = math.hypot(dx, dy)

    if d > r1 + r2 or d < abs(r1 - r2) or d == 0:
        return []

    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h_sq = r1 * r1 - a * a
    if h_sq < 0:
        return []
    h = math.sqrt(h_sq)

    xm = c1x + a * dx / d
    ym = c1y + a * dy / d

    rx = -dy * h / d
    ry = dx * h / d

    if h < 1e-10:
        return [(xm, ym)]

    return [
        (xm + rx, ym + ry),
        (xm - rx, ym - ry),
    ]


def _dist(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def _polar(cx: float, cy: float, r: float, angle: float) -> Tuple[float, float]:
    return (cx + r * math.cos(angle), cy + r * math.sin(angle))


def _intersection_point(
    p1: Tuple[float, float], p2: Tuple[float, float],
    p3: Tuple[float, float], p4: Tuple[float, float]
) -> Optional[Tuple[float, float]]:
    """Return intersection of line p1-p2 with line p3-p4, or None if parallel."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4

    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-10:
        return None

    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / denom
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / denom
    return (px, py)


def _sri_yantra_lines(
    cx: float, cy: float, radius: float
) -> Tuple[List[Tuple[float, float]], List[Tuple[int, int]]]:
    """Compute Sri Yantra triangle vertices and line segments.

    Returns:
        vertices: List of (x, y) points
        segments: List of (v1_idx, v2_idx) for drawing
    """
    vertices = []
    segments = []

    # The Sri Yantra consists of 9 interlocking isosceles triangles
    # inside two concentric circles. We construct exact geometry.

    # Bindu (center point)
    bindu = (cx, cy)
    vertices.append(bindu)

    # The triangles are arranged with apexes touching the outer circle
    # 4 upward-pointing triangles (Shiva) and 5 downward-pointing (Shakti)

    # Upward triangles: apex at bottom, base at top
    # Downward triangles: apex at top, base at bottom

    num_up = 4
    num_down = 5
    total_triangles = num_up + num_down  # 9

    # We place triangles with apexes on the outer circle
    # The innermost triangle is the smallest

    # Method: construct triangles with their apexes and base corners
    # using angular positioning

    # Upward triangles: apex pointing up (toward negative y)
    # Actually, in traditional Sri Yantra:
    # Upward (Shiva) triangles point UP: apex at top, base at bottom
    # Downward (Shakti) triangles point DOWN: apex at bottom, base at top

    # Apex angles for Sri Yantra triangles
    # The apex angle of each triangle decreases from inner to outer

    # Start with the outermost triangles and work inward

    tri_vertices_up: List[List[int]] = []  # vertex indices for each triangle
    tri_vertices_down: List[List[int]] = []

    # Build triangles from outer to inner
    for i in range(total_triangles):
        is_upward = (i % 2 == 0)  # alternate: even = up (Shiva), odd = down (Shakti)
        scale = 1.0 - (i * 0.08)  # Each triangle is slightly smaller
        r = radius * scale

        # Apex angle narrows for inner triangles
        apex_angle = math.radians(25 + (total_triangles - 1 - i) * 5)

        if is_upward:
            # Apex at top
            apex = (cx, cy - r)
            # Base angle spread
            base_half = apex_angle / 2
            base_left = (cx - r * math.sin(base_half), cy + r * math.cos(base_half))
            base_right = (cx + r * math.sin(base_half), cy + r * math.cos(base_half))
        else:
            # Apex at bottom
            apex = (cx, cy + r)
            base_half = apex_angle / 2
            base_left = (cx - r * math.sin(base_half), cy - r * math.cos(base_half))
            base_right = (cx + r * math.sin(base_half), cy - r * math.cos(base_half))

        idx_base = len(vertices)
        vertices.extend([apex, base_left, base_right])
        tri_verts = [idx_base, idx_base + 1, idx_base + 2]
        if is_upward:
            tri_vertices_up.append(tri_verts)
        else:
            tri_vertices_down.append(tri_verts)

        # Triangle edges
        segments.append((idx_base, idx_base + 1))
        segments.append((idx_base + 1, idx_base + 2))
        segments.append((idx_base + 2, idx_base))

    # Add bindu connections (center to key points)
    # The bindu sits at the center of the innermost triangle

    return vertices, segments


# ---------------------------------------------------------------------------
# Main renderer class
# ---------------------------------------------------------------------------

class SacredGeometryRenderer:
    """Renders sacred geometry constructions to SVG or matplotlib.

    All constructions use mathematically exact trigonometry. The renderer
    maintains an internal :class:`Construction` object that accumulates
    geometric elements (circles, lines, triangles, text). Elements can be
    rendered incrementally and output to multiple formats.

    Parameters
    ----------
    width, height : int
        Canvas dimensions in pixels.
    bg_color : str
        Background color for rendered outputs.
    """

    def __init__(
        self,
        width: int = 800,
        height: int = 800,
        bg_color: str = "#0A0A1A",
    ) -> None:
        self.width = width
        self.height = height
        self.bg_color = bg_color
        self._construction = Construction()

    # ------------------------------------------------------------------
    # Core constructions
    # ------------------------------------------------------------------

    def render_seed_of_life(
        self,
        cx: Optional[float] = None,
        cy: Optional[float] = None,
        radius: float = 80.0,
        color: str = "#4A90D9",
        stroke_width: float = 1.5,
    ) -> List[Tuple[float, float, float]]:
        """Render the Seed of Life: 7 overlapping circles.

        The Seed of Life consists of one central circle surrounded by 6
        circles placed on the vertices of a regular hexagon. Each outer
        circle passes through the center of the central circle.

        Parameters
        ----------
        cx, cy : float or None
            Center coordinates. If ``None``, uses canvas center.
        radius : float
            Radius of the central circle (and all 6 surrounding circles).
        color : str
            Stroke color (hex string).
        stroke_width : float
            Line width.

        Returns
        -------
        list[tuple[float, float, float]]
            List of ``(cx, cy, r)`` for each of the 7 circles.
        """
        cx = cx if cx is not None else self.width / 2
        cy = cy if cy is not None else self.height / 2

        circles: List[Tuple[float, float, float]] = []

        # Central circle
        circles.append((cx, cy, radius))
        self._construction.add_circle(
            cx, cy, radius, stroke=color, stroke_width=stroke_width, fill="none"
        )

        # 6 surrounding circles on hexagon vertices
        hex_pts = _hex_points(cx, cy, radius)
        for px, py in hex_pts:
            circles.append((px, py, radius))
            self._construction.add_circle(
                px, py, radius, stroke=color, stroke_width=stroke_width, fill="none"
            )

        return circles

    def render_flower_of_life(
        self,
        cx: Optional[float] = None,
        cy: Optional[float] = None,
        radius: float = 50.0,
        layers: int = 3,
        color: str = "#4A90D9",
        stroke_width: float = 1.2,
    ) -> List[Tuple[float, float, float]]:
        """Render the Flower of Life: extended Seed with *layers* concentric rings.

        Layer structure:
            - Center: 1 circle
            - Ring 1: 6 circles (Seed of Life, total 7)
            - Ring 2: 12 additional circles (Flower of Life, total 19)
            - Ring 3: 18 additional circles (total 37)
            - Ring *n*: 6*n additional circles

        Totals:
            - 1 layer  -> 1 + 6 = 7 circles (Seed of Life)
            - 2 layers -> 1 + 6 + 12 = 19 circles (Flower of Life)
            - 3 layers -> 1 + 6 + 12 + 18 = 37 circles
            - 4 layers -> 1 + 6 + 12 + 18 + 24 = 61 circles
            - 5 layers -> 1 + 6 + 12 + 18 + 24 + 30 = 91 circles

        Parameters
        ----------
        cx, cy : float or None
            Center. ``None`` → canvas center.
        radius : float
            Base circle radius.
        layers : int
            Number of concentric ring layers (≥ 1).
        color : str
            Stroke color.
        stroke_width : float
            Line width.

        Returns
        -------
        list[tuple[float, float, float]]
            All circle definitions ``(cx, cy, r)``.
        """
        cx = cx if cx is not None else self.width / 2
        cy = cy if cy is not None else self.height / 2
        if layers < 1:
            raise ValueError("layers must be >= 1")

        circles: List[Tuple[float, float, float]] = []
        added: set = set()

        def _add(cix: float, ciy: float, cr: float) -> None:
            key = (round(cix, 6), round(ciy, 6))
            if key in added:
                return
            added.add(key)
            circles.append((cix, ciy, cr))
            self._construction.add_circle(
                cix, ciy, cr, stroke=color, stroke_width=stroke_width, fill="none"
            )

        # Central circle
        _add(cx, cy, radius)

        # Build layers from inside out
        # Each layer consists of circles whose centers are at distance
        # (layer * radius) from the center, placed at 60° intervals

        for layer in range(1, layers + 1):
            num_circles = 6 * layer
            dist_from_center = layer * radius
            for i in range(num_circles):
                angle = (2 * math.pi * i) / num_circles
                px = cx + dist_from_center * math.cos(angle)
                py = cy + dist_from_center * math.sin(angle)
                _add(px, py, radius)

        return circles

    def render_fruit_of_life(
        self,
        cx: Optional[float] = None,
        cy: Optional[float] = None,
        radius: float = 60.0,
        color: str = "#E74C3C",
        stroke_width: float = 1.5,
    ) -> List[Tuple[float, float, float]]:
        """Render the Fruit of Life: 13 circles from the Flower of Life.

        The Fruit of Life is a subset of the complete Flower of Life.
        It consists of 13 circles: a central column of 7 circles plus
        3 circles on each side, offset by half a step. This arrangement
        forms the template for Metatron's Cube.

        Parameters
        ----------
        cx, cy : float or None
            Center. ``None`` → canvas center.
        radius : float
            Circle radius.
        color : str
            Stroke color.
        stroke_width : float
            Line width.

        Returns
        -------
        list[tuple[float, float, float]]
            The 13 circle definitions.
        """
        cx = cx if cx is not None else self.width / 2
        cy = cy if cy is not None else self.height / 2

        circles: List[Tuple[float, float, float]] = []

        # The Fruit of Life is extracted from a 3-layer Flower
        # It's essentially the central column + adjacent columns
        # We construct it directly: a hexagonal grid subset

        # Central column (7 circles, but we use a subset of 13 total)
        # Actually, the standard Fruit has 13 circles in this pattern:
        #   . . . . .
        #    . . . .
        #   . . . . .
        # (staggered rows)

        # Build from a triangular lattice
        step_x = radius  # horizontal step
        step_y = radius * SQRT3 / 2  # vertical step in hex grid

        # Define the 13 positions in the Fruit of Life pattern
        # Row 0 (top): 3 circles
        # Row 1: 4 circles (offset)
        # Row 2: 3 circles
        # Row 3: 3 circles (offset)

        positions: List[Tuple[float, float]] = []

        # Center of the fruit pattern
        # Build relative to center
        # Standard layout: central circle + 6 nearest + 6 next-nearest

        # Method: use the hex grid positions that correspond to the Fruit
        # The Fruit is the Seed (1 + 6) plus 6 more at the next ring

        # 1 center
        positions.append((0, 0))

        # 6 inner ring (Seed)
        for i in range(6):
            angle = math.pi / 3 * i
            positions.append((radius * math.cos(angle), radius * math.sin(angle)))

        # 6 outer positions (forming the full Fruit)
        # These are at distance 2*radius, at 30° offsets
        for i in range(6):
            angle = math.pi / 6 + math.pi / 3 * i
            positions.append((2 * radius * math.cos(angle), 2 * radius * math.sin(angle)))

        for px, py in positions:
            abs_x = cx + px
            abs_y = cy + py
            circles.append((abs_x, abs_y, radius))
            self._construction.add_circle(
                abs_x, abs_y, radius,
                stroke=color, stroke_width=stroke_width, fill="none"
            )

        return circles

    def render_metatron_cube(
        self,
        cx: Optional[float] = None,
        cy: Optional[float] = None,
        radius: float = 60.0,
        circle_color: str = "#E74C3C",
        line_color: str = "#F1C40F",
        circle_stroke: float = 1.5,
        line_stroke: float = 0.8,
    ) -> Tuple[List[Tuple[float, float, float]], List[Tuple[float, float, float, float]]]:
        """Render Metatron's Cube: 13 circles + 78 connecting lines.

        Metatron's Cube is built from the Fruit of Life (13 circles)
        with straight lines connecting the center of each circle to
        every other circle. This creates the 78 lines of the Cube and
        reveals the 5 Platonic solids within.

        Parameters
        ----------
        cx, cy : float or None
            Center. ``None`` → canvas center.
        radius : float
            Circle radius.
        circle_color : str
            Circle stroke color.
        line_color : str
            Line color.
        circle_stroke : float
            Circle line width.
        line_stroke : float
            Connecting line width.

        Returns
        -------
        tuple
            ``(circles, lines)`` where *circles* is a list of
            ``(cx, cy, r)`` and *lines* is a list of ``(x1, y1, x2, y2)``.
        """
        cx = cx if cx is not None else self.width / 2
        cy = cy if cy is not None else self.height / 2

        # First get the 13 circles (Fruit of Life)
        circles = self.render_fruit_of_life(
            cx, cy, radius, color=circle_color, stroke_width=circle_stroke
        )

        # Generate all C(13, 2) = 78 connecting lines
        lines: List[Tuple[float, float, float, float]] = []
        n = len(circles)
        for i in range(n):
            for j in range(i + 1, n):
                x1, y1, _ = circles[i]
                x2, y2, _ = circles[j]
                lines.append((x1, y1, x2, y2))
                self._construction.add_line(
                    x1, y1, x2, y2,
                    stroke=line_color, stroke_width=line_stroke, opacity=0.5
                )

        return circles, lines

    def render_sri_yantra(
        self,
        cx: Optional[float] = None,
        cy: Optional[float] = None,
        radius: float = 250.0,
        up_color: str = "#FFD700",
        down_color: str = "#FF6B6B",
        bindu_color: str = "#FFFFFF",
        stroke_width: float = 1.5,
    ) -> Tuple[List[TriangleDef], Tuple[float, float]]:
        """Render the Sri Yantra: 9 interlocking triangles + bindu center.

        The Sri Yantra consists of 9 isosceles triangles:
        - 4 upward-pointing (Shiva/masculine)
        - 5 downward-pointing (Shakti/feminine)

        These interlock to form 43 smaller triangles, surrounded by
        concentric circles and an outer square with T-shaped gates.

        Parameters
        ----------
        cx, cy : float or None
            Center. ``None`` → canvas center.
        radius : float
            Outer radius of the figure.
        up_color, down_color : str
            Colors for upward and downward triangles.
        bindu_color : str
            Color for the central bindu point.
        stroke_width : float
            Line width.

        Returns
        -------
        tuple
            ``(triangles, bindu)`` where *bindu* is ``(x, y)``.
        """
        cx = cx if cx is not None else self.width / 2
        cy = cy if cy is not None else self.height / 2

        triangles: List[TriangleDef] = []

        # The Sri Yantra geometry:
        # 9 triangles arranged with interlocking apexes
        # We construct them with decreasing size from outer to inner

        num_up = 4
        num_down = 5
        total = num_up + num_down

        # Triangles alternate: outermost is DOWNWARD (Shakti), then up, etc.
        # Traditional Sri Yantra: 5 down (Shakti), 4 up (Shiva) = 9 total
        # Starting downward means: layers 0,2,4,6,8 = down (5), 1,3,5,7 = up (4)

        # Apex angles (in radians) for each triangle layer
        # Inner triangles have smaller apex angles
        apex_angles_up = [math.radians(30 + i * 4) for i in range(num_up)]
        apex_angles_down = [math.radians(28 + i * 4) for i in range(num_down)]

        for layer in range(total):
            scale = 1.0 - (layer * 0.085)
            r = radius * scale
            # Outermost (layer 0) is DOWNWARD → is_up = (layer % 2 == 1)
            is_up = (layer % 2 == 1)

            if is_up:
                # Upward triangle: apex at top (negative y)
                up_idx = layer // 2
                apex_angle = apex_angles_up[up_idx] if up_idx < len(apex_angles_up) else math.radians(30)
                apex_y = cy - r
                half_spread = r * math.sin(apex_angle / 2)
                base_y = cy + r * math.cos(apex_angle / 2) - r * (1 - math.cos(apex_angle / 2))
                # Simpler: the base is at distance r from apex along the sides
                side_len = 2 * r * math.sin(apex_angle / 2) / math.sin((math.pi - apex_angle) / 2)
                base_half = side_len * math.sin((math.pi - apex_angle) / 2)

                # Simpler approach: base at cy + r * cos(apex/2) approximation
                base_depth = r * math.cos(apex_angle / 2)
                base_y = cy - r + 2 * base_depth
                half_base = r * math.sin(apex_angle / 2)

                p_apex = (cx, cy - r)
                p_left = (cx - half_base, base_y)
                p_right = (cx + half_base, base_y)

                color = up_color
                fill = up_color
            else:
                # Downward triangle: apex at bottom (positive y)
                idx = layer // 2
                apex_angle = apex_angles_down[idx] if idx < len(apex_angles_down) else math.radians(30)

                base_top = cy - r * math.cos(apex_angle / 2)
                half_base = r * math.sin(apex_angle / 2)

                p_apex = (cx, cy + r)
                p_left = (cx - half_base, base_top)
                p_right = (cx + half_base, base_top)

                color = down_color
                fill = down_color

            alpha = max(0.05, 0.4 - layer * 0.04)
            tri = TriangleDef(
                p1=p_apex,
                p2=p_left,
                p3=p_right,
                stroke=color,
                fill=fill,
                opacity=alpha,
            )
            triangles.append(tri)
            self._construction.triangles.append(tri)

            # Also add as lines for SVG rendering
            self._construction.add_line(
                p_apex[0], p_apex[1], p_left[0], p_left[1],
                stroke=color, stroke_width=stroke_width, opacity=0.8
            )
            self._construction.add_line(
                p_left[0], p_left[1], p_right[0], p_right[1],
                stroke=color, stroke_width=stroke_width, opacity=0.8
            )
            self._construction.add_line(
                p_right[0], p_right[1], p_apex[0], p_apex[1],
                stroke=color, stroke_width=stroke_width, opacity=0.8
            )

        # Bindu (center dot)
        bindu = (cx, cy)
        bindu_r = radius * 0.02
        self._construction.add_circle(
            cx, cy, bindu_r, stroke=bindu_color,
            fill=bindu_color, stroke_width=0
        )
        self._construction.add_text(cx, cy + 20, "Bindu", fill=bindu_color, font_size=10)

        # Outer circles (3 concentric, traditional)
        for i, r_outer in enumerate([radius * 1.02, radius * 1.08, radius * 1.15], 1):
            self._construction.add_circle(
                cx, cy, r_outer, stroke="#888888",
                stroke_width=0.5, fill="none", opacity=0.4
            )

        return triangles, bindu

    def render_tree_of_life(
        self,
        cx: Optional[float] = None,
        cy: Optional[float] = None,
        radius: float = 200.0,
        sephirah_color: str = "#9B59B6",
        path_color: str = "#BDC3C7",
        label_color: str = "#ECF0F1",
        sephirah_radius: float = 18.0,
        stroke_width: float = 1.5,
        show_labels: bool = True,
    ) -> Tuple[List[CircleDef], List[LineDef]]:
        """Render the Tree of Life: 10 Sephirot + 22 paths.

        The Tree of Life (Etz Chaim) consists of 10 spheres (Sephirot)
        connected by 22 paths, forming the primary glyph of Kabbalah.

        Parameters
        ----------
        cx, cy : float or None
            Center. ``None`` → canvas center.
        radius : float
            Overall scale radius.
        sephirah_color : str
            Circle stroke color for Sephirot.
        path_color : str
            Line color for connecting paths.
        label_color : str
            Text label color.
        sephirah_radius : float
            Radius of each Sephirah circle.
        stroke_width : float
            Line width.
        show_labels : bool
            Whether to render Sephirot names.

        Returns
        -------
        tuple
            ``(sephirot_circles, path_lines)``.
        """
        cx = cx if cx is not None else self.width / 2
        cy = cy if cy is not None else self.height / 2

        sephirot: List[CircleDef] = []
        paths: List[LineDef] = []

        # Scale factor to fit in radius
        max_y = max(abs(p[1]) for p in SEPHIROT_POSITIONS)
        scale = (radius / max_y) * 0.8

        # Position Sephirot
        seph_positions: List[Tuple[float, float]] = []
        for i, (rx, ry) in enumerate(SEPHIROT_POSITIONS):
            px = cx + rx * scale
            py = cy - ry * scale  # Flip Y for display
            seph_positions.append((px, py))

            circle = CircleDef(
                cx=px, cy=py, r=sephirah_radius,
                stroke=sephirah_color, stroke_width=stroke_width,
                fill=sephirah_color, opacity=0.15,
            )
            sephirot.append(circle)
            self._construction.circles.append(circle)

            # Inner smaller circle
            inner = CircleDef(
                cx=px, cy=py, r=sephirah_radius * 0.6,
                stroke=sephirah_color, stroke_width=stroke_width * 0.7,
                fill="none", opacity=0.5,
            )
            self._construction.circles.append(inner)

            if show_labels:
                self._construction.add_text(
                    px, py + sephirah_radius + 14,
                    SEPHIROT_NAMES[i],
                    fill=label_color, font_size=9,
                )

        # Draw paths
        for a_idx, b_idx in TREE_PATHS:
            x1, y1 = seph_positions[a_idx]
            x2, y2 = seph_positions[b_idx]

            line = LineDef(
                x1, y1, x2, y2,
                stroke=path_color, stroke_width=stroke_width * 0.8,
                opacity=0.6,
            )
            paths.append(line)
            self._construction.lines.append(line)

        return sephirot, paths

    def render_platonic_solid(
        self,
        cx: Optional[float] = None,
        cy: Optional[float] = None,
        radius: float = 150.0,
        solid_type: str = "dodecahedron",
        color: str = "#3498DB",
        stroke_width: float = 1.5,
    ) -> Tuple[List[Any], List[Any]]:
        """Render a 2D projection of a Platonic solid.

        The five Platonic solids are:
            - ``tetrahedron`` : 4 faces, 4 vertices, 6 edges
            - ``cube`` / ``hexahedron`` : 6 faces, 8 vertices, 12 edges
            - ``octahedron`` : 8 faces, 6 vertices, 12 edges
            - ``dodecahedron`` : 12 faces, 20 vertices, 30 edges
            - ``icosahedron`` : 20 faces, 12 vertices, 30 edges

        Parameters
        ----------
        cx, cy : float or None
            Center. ``None`` → canvas center.
        radius : float
            Circumradius of the solid.
        solid_type : str
            One of the five solid names (case-insensitive).
        color : str
            Line color.
        stroke_width : float
            Line width.

        Returns
        -------
        tuple
            ``(vertices, edges)`` where *vertices* is a list of
            ``(x, y)`` and *edges* is a list of ``(v1_idx, v2_idx)``.
        """
        cx = cx if cx is not None else self.width / 2
        cy = cy if cy is not None else self.height / 2

        solid_type = solid_type.lower().strip()

        # 3D vertex definitions for each solid
        # We use canonical coordinates and orthographic-project to 2D

        if solid_type in ("tetrahedron",):
            # Regular tetrahedron vertices
            a = 1.0 / math.sqrt(3)
            vertices_3d = [
                (a, a, a), (-a, -a, a), (-a, a, -a), (a, -a, -a),
            ]
            edges = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]

        elif solid_type in ("cube", "hexahedron"):
            a = 1.0 / math.sqrt(3)
            vertices_3d = [
                (-a, -a, -a), (a, -a, -a), (a, a, -a), (-a, a, -a),
                (-a, -a, a), (a, -a, a), (a, a, a), (-a, a, a),
            ]
            edges = [
                (0, 1), (1, 2), (2, 3), (3, 0),  # bottom
                (4, 5), (5, 6), (6, 7), (7, 4),  # top
                (0, 4), (1, 5), (2, 6), (3, 7),  # vertical
            ]

        elif solid_type in ("octahedron",):
            vertices_3d = [
                (1, 0, 0), (-1, 0, 0), (0, 1, 0),
                (0, -1, 0), (0, 0, 1), (0, 0, -1),
            ]
            edges = [
                (0, 2), (0, 3), (0, 4), (0, 5),
                (1, 2), (1, 3), (1, 4), (1, 5),
                (2, 4), (2, 5), (3, 4), (3, 5),
            ]

        elif solid_type in ("dodecahedron",):
            # Golden ratio-based construction
            a, b = 1.0 / PHI, PHI
            c = 1.0
            # Normalize
            norm = math.sqrt(3)
            vertices_3d = [
                (a / norm, b / norm, 0), (-a / norm, b / norm, 0),
                (a / norm, -b / norm, 0), (-a / norm, -b / norm, 0),
                (b / norm, 0, a / norm), (b / norm, 0, -a / norm),
                (-b / norm, 0, a / norm), (-b / norm, 0, -a / norm),
                (0, a / norm, b / norm), (0, -a / norm, b / norm),
                (0, a / norm, -b / norm), (0, -a / norm, -b / norm),
                (c / norm, c / norm, c / norm), (c / norm, c / norm, -c / norm),
                (c / norm, -c / norm, c / norm), (c / norm, -c / norm, -c / norm),
                (-c / norm, c / norm, c / norm), (-c / norm, c / norm, -c / norm),
                (-c / norm, -c / norm, c / norm), (-c / norm, -c / norm, -c / norm),
            ]
            # Dodecahedron edge connections
            edges = [
                (0, 8), (0, 10), (0, 12), (0, 13),
                (1, 8), (1, 10), (1, 16), (1, 17),
                (2, 9), (2, 11), (2, 14), (2, 15),
                (3, 9), (3, 11), (3, 18), (3, 19),
                (4, 8), (4, 9), (4, 12), (4, 14),
                (5, 10), (5, 11), (5, 13), (5, 15),
                (6, 8), (6, 9), (6, 16), (6, 18),
                (7, 10), (7, 11), (7, 17), (7, 19),
                (12, 13), (12, 14), (13, 15), (14, 15),
                (16, 17), (16, 18), (17, 19), (18, 19),
            ]

        elif solid_type in ("icosahedron",):
            vertices_3d = [
                (0, 1, PHI), (0, 1, -PHI), (0, -1, PHI), (0, -1, -PHI),
                (1, PHI, 0), (1, -PHI, 0), (-1, PHI, 0), (-1, -PHI, 0),
                (PHI, 0, 1), (PHI, 0, -1), (-PHI, 0, 1), (-PHI, 0, -1),
            ]
            # Normalize
            norm = math.sqrt(1 + PHI * PHI)
            vertices_3d = [(x / norm, y / norm, z / norm) for x, y, z in vertices_3d]
            edges = [
                (0, 2), (0, 4), (0, 6), (0, 8), (0, 10),
                (1, 3), (1, 4), (1, 6), (1, 9), (1, 11),
                (2, 5), (2, 7), (2, 8), (2, 10),
                (3, 5), (3, 7), (3, 9), (3, 11),
                (4, 6), (4, 8), (4, 9),
                (5, 7), (5, 8), (5, 9),
                (6, 10), (6, 11),
                (7, 10), (7, 11),
                (8, 9),
                (10, 11),
            ]
        else:
            raise ValueError(
                f"Unknown Platonic solid: {solid_type}. "
                f"Choose from: tetrahedron, cube/hexahedron, octahedron, "
                f"dodecahedron, icosahedron."
            )

        # Simple orthographic projection: drop z, scale
        angle_x = math.radians(20)
        angle_y = math.radians(30)

        cos_x, sin_x = math.cos(angle_x), math.sin(angle_x)
        cos_y, sin_y = math.cos(angle_y), math.sin(angle_y)

        vertices_2d: List[Tuple[float, float]] = []
        for vx, vy, vz in vertices_3d:
            # Rotate around X then Y
            y1 = vy * cos_x - vz * sin_x
            z1 = vy * sin_x + vz * cos_x
            x1 = vx * cos_y + z1 * sin_y
            z2 = -vx * sin_y + z1 * cos_y
            # Project (drop z2)
            px = cx + x1 * radius
            py = cy - y1 * radius  # Flip Y
            vertices_2d.append((px, py))

            # Add small circle at vertex
            self._construction.add_circle(
                px, py, 3, stroke=color, fill=color, stroke_width=0
            )

        # Draw edges
        for i, j in edges:
            x1, y1 = vertices_2d[i]
            x2, y2 = vertices_2d[j]
            self._construction.add_line(
                x1, y1, x2, y2,
                stroke=color, stroke_width=stroke_width, opacity=0.7
            )

        return vertices_2d, edges

    def render_golden_spiral(
        self,
        cx: Optional[float] = None,
        cy: Optional[float] = None,
        radius: float = 20.0,
        turns: int = 3,
        color: str = "#2ECC71",
        stroke_width: float = 2.0,
        show_squares: bool = True,
    ) -> List[Tuple[float, float]]:
        """Render the Golden Spiral: logarithmic spiral with φ growth.

        The spiral grows by a factor of φ (golden ratio) every quarter turn.
        It is inscribed in a series of golden rectangles.

        Parameters
        ----------
        cx, cy : float or None
            Starting center. ``None`` → canvas center.
        radius : float
            Initial radius (first quarter-circle).
        turns : int
            Number of complete rotations.
        color : str
            Spiral color.
        stroke_width : float
            Line width.
        show_squares : bool
            Whether to draw the bounding golden rectangles.

        Returns
        -------
        list[tuple[float, float]]
            Sampled points along the spiral path.
        """
        cx = cx if cx is not None else self.width / 2
        cy = cy if cy is not None else self.height / 2
        if turns < 0.25:
            raise ValueError("turns must be >= 0.25")

        # The golden spiral: r = a * exp(b * θ) where b = ln(φ) / (π/2)
        b = math.log(PHI) / (math.pi / 2)

        points: List[Tuple[float, float]] = []
        num_samples = int(turns * 200)

        # Compute spiral center offset so it emanates from (cx, cy)
        # Starting point: θ = 0, r = radius
        for i in range(num_samples + 1):
            theta = 2 * math.pi * turns * i / num_samples
            r = radius * math.exp(b * theta)
            px = cx + r * math.cos(theta)
            py = cy + r * math.sin(theta)
            points.append((px, py))

        # Draw the spiral as a polyline approximation
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            opacity = 1.0 - 0.5 * (i / len(points))
            self._construction.add_line(
                x1, y1, x2, y2,
                stroke=color, stroke_width=stroke_width, opacity=opacity
            )

        # Draw golden rectangles / squares
        if show_squares:
            # Each quarter turn, the spiral is tangent to a square's corner
            # We draw these as decorative elements
            rect_color = color
            for q in range(int(turns * 4) + 1):
                theta_q = math.pi / 2 * q
                r_q = radius * math.exp(b * theta_q)
                px = cx + r_q * math.cos(theta_q)
                py = cy + r_q * math.sin(theta_q)
                sq_r = r_q * (PHI - 1)
                self._construction.add_circle(
                    px, py, sq_r * 0.15,
                    stroke=rect_color, fill="none",
                    stroke_width=0.5, opacity=0.3
                )

        # Add center dot
        self._construction.add_circle(
            cx, cy, 4, stroke=color, fill=color, stroke_width=0
        )

        # Label
        self._construction.add_text(
            cx, cy + radius * 0.5,
            f"φ = {PHI:.6f}...",
            fill=color, font_size=11,
        )

        return points

    def render_glyph_sequence(
        self,
        sequence: List[str],
        layout: str = "grid",
        padding: float = 20.0,
    ) -> Dict[str, Any]:
        """Render a sequence of glyph names as a composite diagram.

        Recognized glyphs:
            ``seed``, ``flower``, ``fruit``, ``metatron``, ``sri_yantra``,
            ``tree``, ``tetrahedron``, ``cube``, ``octahedron``,
            ``dodecahedron``, ``icosahedron``, ``golden_spiral``

        Parameters
        ----------
        sequence : list[str]
            Names of glyphs to render in order.
        layout : str
            ``"grid"``, ``"circular"``, or ``"flow"``.
        padding : float
            Spacing between elements.

        Returns
        -------
        dict
            Metadata about the layout: ``{"layout", "positions", "count"}``.
        """
        n = len(sequence)
        if n == 0:
            return {"layout": layout, "positions": [], "count": 0}

        # Compute positions based on layout
        if layout == "grid":
            cols = math.ceil(math.sqrt(n))
            rows = math.ceil(n / cols)
            cell_w = (self.width - 2 * padding) / cols
            cell_h = (self.height - 2 * padding) / rows
            max_r = min(cell_w, cell_h) * 0.35

            positions: List[Tuple[float, float]] = []
            for i in range(n):
                col = i % cols
                row = i // cols
                px = padding + cell_w * (col + 0.5)
                py = padding + cell_h * (row + 0.5)
                positions.append((px, py))

        elif layout == "circular":
            center_x, center_y = self.width / 2, self.height / 2
            layout_radius = min(self.width, self.height) * 0.35
            positions = []
            for i in range(n):
                angle = 2 * math.pi * i / n - math.pi / 2
                px = center_x + layout_radius * math.cos(angle)
                py = center_y + layout_radius * math.sin(angle)
                positions.append((px, py))
            max_r = min(self.width, self.height) * 0.12

        elif layout == "flow":
            # Horizontal flow from left to right
            spacing = (self.width - 2 * padding) / max(n, 1)
            center_y = self.height / 2
            positions = []
            for i in range(n):
                px = padding + spacing * (i + 0.5)
                py = center_y
                positions.append((px, py))
            max_r = min(spacing * 0.4, self.height * 0.35)

        else:
            raise ValueError(f"Unknown layout: {layout}. Use 'grid', 'circular', or 'flow'.")

        # Render each glyph at its position
        glyph_map = {
            "seed": self.render_seed_of_life,
            "flower": self.render_flower_of_life,
            "fruit": self.render_fruit_of_life,
            "metatron": self.render_metatron_cube,
            "sri_yantra": self.render_sri_yantra,
            "tree": self.render_tree_of_life,
            "tetrahedron": lambda cx, cy, r, **kw: self.render_platonic_solid(cx, cy, r, "tetrahedron", **kw),
            "cube": lambda cx, cy, r, **kw: self.render_platonic_solid(cx, cy, r, "cube", **kw),
            "octahedron": lambda cx, cy, r, **kw: self.render_platonic_solid(cx, cy, r, "octahedron", **kw),
            "dodecahedron": lambda cx, cy, r, **kw: self.render_platonic_solid(cx, cy, r, "dodecahedron", **kw),
            "icosahedron": lambda cx, cy, r, **kw: self.render_platonic_solid(cx, cy, r, "icosahedron", **kw),
            "golden_spiral": self.render_golden_spiral,
        }

        for i, glyph_name in enumerate(sequence):
            px, py = positions[i]
            name = glyph_name.lower().strip().replace(" ", "_")

            if name in glyph_map:
                try:
                    if name in ("golden_spiral",):
                        glyph_map[name](px, py, max_r * 0.15, turns=2, stroke_width=1.0)
                    elif name in ("metatron",):
                        glyph_map[name](px, py, max_r * 0.4, circle_stroke=1.0, line_stroke=0.5)
                    elif name in ("sri_yantra",):
                        glyph_map[name](px, py, max_r * 0.8, stroke_width=1.0)
                    elif name in ("tree",):
                        glyph_map[name](px, py, max_r * 0.8, sephirah_radius=8, stroke_width=1.0)
                    else:
                        glyph_map[name](px, py, max_r * 0.4, stroke_width=1.2)
                except Exception as e:
                    # Add error indicator
                    self._construction.add_text(
                        px, py, f"!{name}", fill="#FF0000", font_size=10
                    )
            else:
                # Unknown glyph: draw placeholder
                self._construction.add_circle(
                    px, py, max_r * 0.3,
                    stroke="#666666", fill="none", stroke_width=1,
                )
                self._construction.add_text(
                    px, py + 5, name[:8], fill="#888888", font_size=8,
                )

        # Add title
        self._construction.add_text(
            self.width / 2, padding / 2,
            f"Glyph Sequence ({layout}): {', '.join(sequence[:5])}{'...' if n > 5 else ''}",
            fill="#CCCCCC", font_size=14,
        )

        return {
            "layout": layout,
            "positions": positions,
            "count": n,
        }

    # ------------------------------------------------------------------
    # Output methods
    # ------------------------------------------------------------------

    def to_svg(self, filepath: Optional[str] = None) -> str:
        """Convert the current construction to an SVG string.

        Generates a complete SVG document with proper ``viewBox``,
        including all circles, lines, triangles, and text labels.

        Parameters
        ----------
        filepath : str or None
            If provided, saves SVG to this path.

        Returns
        -------
        str
            The complete SVG XML string.
        """
        ns = "http://www.w3.org/2000/svg"

        svg_parts = [
            f'<svg xmlns="{ns}" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}" style="background-color:{self.bg_color}">',
            f'  <rect width="100%" height="100%" fill="{self.bg_color}"/>',
        ]

        # Circles
        for c in self._construction.circles:
            fill = c.fill if c.fill else "none"
            svg_parts.append(
                f'  <circle cx="{c.cx:.2f}" cy="{c.cy:.2f}" r="{c.r:.2f}" '
                f'stroke="{c.stroke}" stroke-width="{c.stroke_width}" '
                f'fill="{fill}" opacity="{c.opacity}"/>'
            )

        # Lines
        for ln in self._construction.lines:
            svg_parts.append(
                f'  <line x1="{ln.x1:.2f}" y1="{ln.y1:.2f}" '
                f'x2="{ln.x2:.2f}" y2="{ln.y2:.2f}" '
                f'stroke="{ln.stroke}" stroke-width="{ln.stroke_width}" '
                f'opacity="{ln.opacity}"/>'
            )

        # Triangles
        for tri in self._construction.triangles:
            pts = f"{tri.p1[0]:.2f},{tri.p1[1]:.2f} {tri.p2[0]:.2f},{tri.p2[1]:.2f} {tri.p3[0]:.2f},{tri.p3[1]:.2f}"
            fill = tri.fill if tri.fill else "none"
            svg_parts.append(
                f'  <polygon points="{pts}" stroke="{tri.stroke}" '
                f'fill="{fill}" opacity="{tri.opacity}"/>'
            )

        # Text labels
        for t in self._construction.texts:
            anchor_map = {
                "middle": "middle", "start": "start", "end": "end",
                "left": "start", "right": "end", "center": "middle",
            }
            anchor = anchor_map.get(t.anchor, "middle")
            svg_parts.append(
                f'  <text x="{t.x:.2f}" y="{t.y:.2f}" '
                f'text-anchor="{anchor}" fill="{t.fill}" '
                f'font-size="{t.font_size}px" opacity="{t.opacity}" '
                f'font-family="sans-serif">{self._xml_escape(t.text)}</text>'
            )

        svg_parts.append("</svg>")
        svg_str = "\n".join(svg_parts)

        if filepath:
            path = Path(filepath)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(svg_str, encoding="utf-8")

        return svg_str

    @staticmethod
    def _xml_escape(text: str) -> str:
        """Escape special XML characters."""
        return (
            text.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
        )

    def to_image(
        self,
        filepath: Optional[str] = None,
        dpi: int = 100,
        antialias: bool = True,
    ) -> Any:
        """Render the current construction to a PIL Image via matplotlib.

        Parameters
        ----------
        filepath : str or None
            If provided, saves image to this path.
        dpi : int
            Image resolution.
        antialias : bool
            Enable anti-aliasing.

        Returns
        -------
        PIL.Image.Image or None
            The rendered image, or ``None`` if matplotlib/PIL unavailable.
        """
        if not _HAS_MPL or not _HAS_PIL:
            raise ImportError(
                "matplotlib and PIL are required for image rendering. "
                f"matplotlib: {_HAS_MPL}, PIL: {_HAS_PIL}"
            )

        fig, ax = plt.subplots(figsize=(self.width / dpi, self.height / dpi), dpi=dpi)
        fig.patch.set_facecolor(self.bg_color)
        ax.set_facecolor(self.bg_color)
        ax.set_xlim(0, self.width)
        ax.set_ylim(self.height, 0)
        ax.set_aspect("equal")
        ax.axis("off")

        # Draw circles
        for c in self._construction.circles:
            fill_color = c.fill if c.fill != "none" else "none"
            edge = plt.Circle(
                (c.cx, c.cy), c.r,
                fill=fill_color != "none",
                facecolor=fill_color if fill_color != "none" else "none",
                edgecolor=c.stroke,
                linewidth=c.stroke_width,
                alpha=c.opacity,
            )
            ax.add_patch(edge)

        # Draw lines
        for ln in self._construction.lines:
            ax.plot(
                [ln.x1, ln.x2], [ln.y1, ln.y2],
                color=ln.stroke, linewidth=ln.stroke_width,
                alpha=ln.opacity,
            )

        # Draw triangles
        for tri in self._construction.triangles:
            poly = plt.Polygon(
                [tri.p1, tri.p2, tri.p3],
                fill=tri.fill != "none",
                facecolor=tri.fill if tri.fill != "none" else "none",
                edgecolor=tri.stroke,
                linewidth=1.5,
                alpha=tri.opacity,
            )
            ax.add_patch(poly)

        # Draw text
        for t in self._construction.texts:
            ha = "center"
            if t.anchor in ("start", "left"):
                ha = "left"
            elif t.anchor in ("end", "right"):
                ha = "right"
            ax.text(
                t.x, t.y, t.text,
                color=t.fill, fontsize=t.font_size,
                ha=ha, va="center", alpha=t.opacity,
            )

        plt.tight_layout(pad=0)
        fig.canvas.draw()

        # Convert to PIL Image
        w, h = fig.canvas.get_width_height()
        buf = fig.canvas.tostring_rgb()
        img = Image.frombytes("RGB", (w, h), buf)

        if antialias and img.size[0] > self.width:
            img = img.resize((self.width, self.height), Image.LANCZOS)

        plt.close(fig)

        if filepath:
            path = Path(filepath)
            path.parent.mkdir(parents=True, exist_ok=True)
            img.save(filepath)

        return img

    def clear(self) -> None:
        """Clear the current construction, removing all elements."""
        self._construction.clear()

    @property
    def construction(self) -> Construction:
        """Access the internal :class:`Construction` object."""
        return self._construction


# ---------------------------------------------------------------------------
# Standalone quick-render functions
# ---------------------------------------------------------------------------

def quick_render_seed_of_life(
    filepath: str,
    radius: float = 100.0,
    width: int = 400,
    height: int = 400,
) -> str:
    """Quickly render a Seed of Life and save to file.

    Parameters
    ----------
    filepath : str
        Output path (``.svg`` or image extension).
    radius : float
        Circle radius.
    width, height : int
        Canvas size.

    Returns
    -------
    str
        The file path written.
    """
    renderer = SacredGeometryRenderer(width=width, height=height)
    renderer.render_seed_of_life(radius=radius, color="#4A90D9")

    if filepath.lower().endswith(".svg"):
        renderer.to_svg(filepath)
    else:
        renderer.to_image(filepath)

    return filepath


def quick_render_flower_of_life(
    filepath: str,
    layers: int = 3,
    radius: float = 50.0,
    width: int = 600,
    height: int = 600,
) -> str:
    """Quickly render a Flower of Life and save to file.

    Parameters
    ----------
    filepath : str
        Output path (``.svg`` or image extension).
    layers : int
        Number of layers (1–5 recommended).
    radius : float
        Base circle radius.
    width, height : int
        Canvas size.

    Returns
    -------
    str
        The file path written.
    """
    renderer = SacredGeometryRenderer(width=width, height=height)
    renderer.render_flower_of_life(radius=radius, layers=layers, color="#4A90D9")

    if filepath.lower().endswith(".svg"):
        renderer.to_svg(filepath)
    else:
        renderer.to_image(filepath)

    return filepath


def quick_render_metatron_cube(
    filepath: str,
    radius: float = 80.0,
    width: int = 500,
    height: int = 500,
) -> str:
    """Quickly render Metatron's Cube and save to file.

    Parameters
    ----------
    filepath : str
        Output path (``.svg`` or image extension).
    radius : float
        Circle radius.
    width, height : int
        Canvas size.

    Returns
    -------
    str
        The file path written.
    """
    renderer = SacredGeometryRenderer(width=width, height=height)
    renderer.render_metatron_cube(radius=radius)

    if filepath.lower().endswith(".svg"):
        renderer.to_svg(filepath)
    else:
        renderer.to_image(filepath)

    return filepath


def quick_render_sri_yantra(
    filepath: str,
    radius: float = 250.0,
    width: int = 600,
    height: int = 600,
) -> str:
    """Quickly render Sri Yantra and save to file.

    Parameters
    ----------
    filepath : str
        Output path.
    radius : float
        Outer radius.
    width, height : int
        Canvas size.

    Returns
    -------
    str
        The file path written.
    """
    renderer = SacredGeometryRenderer(width=width, height=height)
    renderer.render_sri_yantra(radius=radius)

    if filepath.lower().endswith(".svg"):
        renderer.to_svg(filepath)
    else:
        renderer.to_image(filepath)

    return filepath


def quick_render_tree_of_life(
    filepath: str,
    radius: float = 200.0,
    width: int = 500,
    height: int = 600,
) -> str:
    """Quickly render Tree of Life and save to file.

    Parameters
    ----------
    filepath : str
        Output path.
    radius : float
        Overall scale.
    width, height : int
        Canvas size.

    Returns
    -------
    str
        The file path written.
    """
    renderer = SacredGeometryRenderer(width=width, height=height)
    renderer.render_tree_of_life(radius=radius)

    if filepath.lower().endswith(".svg"):
        renderer.to_svg(filepath)
    else:
        renderer.to_image(filepath)

    return filepath


def quick_render_golden_spiral(
    filepath: str,
    turns: int = 3,
    radius: float = 15.0,
    width: int = 600,
    height: int = 600,
) -> str:
    """Quickly render Golden Spiral and save to file.

    Parameters
    ----------
    filepath : str
        Output path.
    turns : int
        Number of rotations.
    radius : float
        Starting radius.
    width, height : int
        Canvas size.

    Returns
    -------
    str
        The file path written.
    """
    renderer = SacredGeometryRenderer(width=width, height=height)
    renderer.render_golden_spiral(radius=radius, turns=turns)

    if filepath.lower().endswith(".svg"):
        renderer.to_svg(filepath)
    else:
        renderer.to_image(filepath)

    return filepath


# ---------------------------------------------------------------------------
# CLI / self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import tempfile

    print("Sacred Geometry Renderer - Self Test")
    print("=" * 50)

    out_dir = Path(tempfile.gettempdir()) / "sacred_geometry_test"
    out_dir.mkdir(exist_ok=True)

    tests = [
        ("seed_of_life", lambda r: r.render_seed_of_life(radius=80)),
        ("flower_of_life_3", lambda r: r.render_flower_of_life(radius=45, layers=3)),
        ("flower_of_life_5", lambda r: r.render_flower_of_life(radius=30, layers=5)),
        ("fruit_of_life", lambda r: r.render_fruit_of_life(radius=55)),
        ("metatron_cube", lambda r: r.render_metatron_cube(radius=55)),
        ("sri_yantra", lambda r: r.render_sri_yantra(radius=200)),
        ("tree_of_life", lambda r: r.render_tree_of_life(radius=180)),
        ("golden_spiral", lambda r: r.render_golden_spiral(radius=15, turns=3)),
        ("tetrahedron", lambda r: r.render_platonic_solid(radius=120, solid_type="tetrahedron")),
        ("cube", lambda r: r.render_platonic_solid(radius=120, solid_type="cube")),
        ("octahedron", lambda r: r.render_platonic_solid(radius=120, solid_type="octahedron")),
        ("dodecahedron", lambda r: r.render_platonic_solid(radius=120, solid_type="dodecahedron")),
        ("icosahedron", lambda r: r.render_platonic_solid(radius=120, solid_type="icosahedron")),
    ]

    for name, render_fn in tests:
        renderer = SacredGeometryRenderer(width=500, height=500)
        try:
            render_fn(renderer)
            svg_path = out_dir / f"{name}.svg"
            renderer.to_svg(str(svg_path))
            print(f"  ✓ {name:20s} -> {svg_path}")
        except Exception as e:
            print(f"  ✗ {name:20s} -> ERROR: {e}")

    # Test glyph sequence
    seq_renderer = SacredGeometryRenderer(width=800, height=400)
    seq_renderer.render_glyph_sequence(
        ["seed", "flower", "metatron", "golden_spiral"],
        layout="flow",
    )
    seq_path = out_dir / "glyph_sequence.svg"
    seq_renderer.to_svg(str(seq_path))
    print(f"  ✓ glyph_sequence       -> {seq_path}")

    print(f"\nAll test files written to: {out_dir}")
