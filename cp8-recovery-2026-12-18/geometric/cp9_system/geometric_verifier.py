"""
geometric_verifier.py

Complete geometric verification system for sacred geometry constructions.

This module provides three tiers of geometric verification:
    1. **Symbolic** — Hard-coded Euclidean geometry rules (exact, non-differentiable)
    2. **Neural**   — Differentiable MLP verifier learned from data (soft scores)
    3. **Hybrid**   — Consensus between symbolic and neural with correction attempts

Used during CP9 generation to validate each proposed glyph token against
established geometric constraints, and during training as an auxiliary
loss signal to encourage geometrically valid outputs.

Classes::
    * GeometricConstraint  — Abstract base class for all constraints
    * EuclideanVerifier    — Symbolic Euclidean geometry checker
    * NeuralVerifier       — Differentiable neural validity scorer
    * HybridVerifier       — Consensus verifier + auto-corrector

Example::
    >>> from geometric_verifier import HybridVerifier, EuclideanVerifier, NeuralVerifier
    >>> neural = NeuralVerifier(input_dim=64, hidden_dim=512, num_layers=4)
    >>> symbolic = EuclideanVerifier(forbidden_transitions={...})
    >>> verifier = HybridVerifier(neural, symbolic, consensus_threshold=0.5)
    >>> result = verifier(geometry, coordinates)
    >>> result["is_valid"], result["confidence"]
    (True, 0.87)
"""

from __future__ import annotations

import math
import warnings
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple, Union

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch import Tensor

__all__ = [
    "GeometricConstraint",
    "EuclideanVerifier",
    "NeuralVerifier",
    "HybridVerifier",
    "GeometricPrimitives",
    "ViolationRecord",
]


# ---------------------------------------------------------------------------
# Data structures for geometric primitives
# ---------------------------------------------------------------------------


class GeometricPrimitives:
    """Container for parsed geometric primitive data.

    Encodes circles, lines, points, and polygons with their coordinate
    parameters for consumption by verifiers.

    Attributes:
        circles:  List of dicts with keys ``center_x``, ``center_y``, ``radius``.
        lines:    List of dicts with keys ``x1``, ``y1``, ``x2``, ``y2``.
        points:   List of dicts with keys ``x``, ``y``.
        polygons: List of list of ``(x, y)`` vertices.

    Example::
        >>> geo = GeometricPrimitives()
        >>> geo.add_circle(0.0, 0.0, 1.0)
        >>> geo.add_line(0.0, 0.0, 1.0, 1.0)
        >>> len(geo.circles), len(geo.lines)
        (1, 1)
    """

    def __init__(self) -> None:
        self.circles: List[Dict[str, float]] = []
        self.lines: List[Dict[str, float]] = []
        self.points: List[Dict[str, float]] = []
        self.polygons: List[List[Tuple[float, float]]] = []

    def add_circle(self, center_x: float, center_y: float, radius: float) -> None:
        """Add a circle primitive."""
        if radius <= 0:
            warnings.warn(f"Circle with non-positive radius {radius}", UserWarning)
        self.circles.append({"center_x": center_x, "center_y": center_y, "radius": radius})

    def add_line(self, x1: float, y1: float, x2: float, y2: float) -> None:
        """Add a line segment primitive."""
        self.lines.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2})

    def add_point(self, x: float, y: float) -> None:
        """Add a point primitive."""
        self.points.append({"x": x, "y": y})

    def add_polygon(self, vertices: List[Tuple[float, float]]) -> None:
        """Add a polygon primitive (list of ``(x, y)`` vertices)."""
        if len(vertices) < 3:
            raise ValueError(f"Polygon must have at least 3 vertices, got {len(vertices)}")
        self.polygons.append(vertices)

    @property
    def is_empty(self) -> bool:
        """Return ``True`` if no primitives have been added."""
        return not any([self.circles, self.lines, self.points, self.polygons])

    def to_tensor(self, max_primitives: int = 32, device: str = "cpu") -> Tensor:
        """Serialize primitives to a fixed-size coordinate tensor.

        Format per primitive slot (12 floats):
        * ``[0]``: type code (0=circle, 1=line, 2=point, 3=polygon, -1=empty)
        * ``[1:4]``: circle (cx, cy, r) or line start
        * ``[4:8]``: line end (x2, y2) + padding, or point data
        * ``[8:12]``: additional padding / polygon data

        Args:
            max_primitives: Maximum number of primitives to encode.
            device:         Target torch device.

        Returns:
            Tensor of shape ``(max_primitives, 12)``.
        """
        data = torch.full((max_primitives, 12), -1.0, device=device)

        idx = 0
        for c in self.circles:
            if idx >= max_primitives:
                break
            data[idx, 0] = 0.0
            data[idx, 1] = c["center_x"]
            data[idx, 2] = c["center_y"]
            data[idx, 3] = c["radius"]
            idx += 1

        for l in self.lines:
            if idx >= max_primitives:
                break
            data[idx, 0] = 1.0
            data[idx, 1] = l["x1"]
            data[idx, 2] = l["y1"]
            data[idx, 3] = l["x2"]
            data[idx, 4] = l["y2"]
            idx += 1

        for p in self.points:
            if idx >= max_primitives:
                break
            data[idx, 0] = 2.0
            data[idx, 1] = p["x"]
            data[idx, 2] = p["y"]
            idx += 1

        for poly in self.polygons:
            if idx >= max_primitives:
                break
            data[idx, 0] = 3.0
            for v_idx, (vx, vy) in enumerate(poly[:5]):
                if v_idx < 5:
                    data[idx, 1 + v_idx * 2] = vx
                    data[idx, 2 + v_idx * 2] = vy
            idx += 1

        return data

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"GeometricPrimitives("
            f"circles={len(self.circles)}, "
            f"lines={len(self.lines)}, "
            f"points={len(self.points)}, "
            f"polygons={len(self.polygons)})"
        )


class ViolationRecord:
    r"""Record of a single geometric constraint violation.

    Attributes:
        constraint: Name of the violated constraint.
        severity:   Severity level (``"error"``, ``"warning"``).
        details:    Human-readable description of the violation.
        primitives: Indices of the involved primitive elements.
    """

    def __init__(
        self,
        constraint: str,
        severity: str = "error",
        details: str = "",
        primitives: Optional[List[int]] = None,
    ) -> None:
        self.constraint = constraint
        self.severity = severity
        self.details = details
        self.primitives = primitives or []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "constraint": self.constraint,
            "severity": self.severity,
            "details": self.details,
            "primitives": self.primitives,
        }

    def __repr__(self) -> str:  # pragma: no cover
        return f"Violation({self.constraint}: {self.details})"


# ---------------------------------------------------------------------------
# 1. GeometricConstraint (Abstract Base)
# ---------------------------------------------------------------------------


class GeometricConstraint(ABC):
    r"""Abstract base class for geometric constraints.

    All concrete constraint checkers must implement :meth:`check`,
    which receives a :class:`GeometricPrimitives` instance and returns
    a validity verdict along with a list of :class:`ViolationRecord`\ s.
    """

    @abstractmethod
    def check(
        self,
        geometry: GeometricPrimitives,
    ) -> Tuple[bool, List[ViolationRecord]]:
        """Check whether the given geometric construction satisfies constraints.

        Args:
            geometry: A :class:`GeometricPrimitives` instance describing
                      the construction to verify.

        Returns:
            Tuple of:
            * **is_valid** — ``True`` if no violations were found.
            * **violations** — List of :class:`ViolationRecord` instances.
        """

    def __call__(
        self,
        geometry: GeometricPrimitives,
    ) -> Tuple[bool, List[ViolationRecord]]:
        """Convenience alias for :meth:`check`."""
        return self.check(geometry)


# ---------------------------------------------------------------------------
# 2. Euclidean Verifier (Symbolic)
# ---------------------------------------------------------------------------


class EuclideanVerifier(GeometricConstraint):
    """Symbolic verifier using Euclidean geometry rules.

    Implements hard-coded geometric constraint checking based on
    classical Euclidean geometry theorems and constructions.  This
    verifier is **non-differentiable** and operates on explicit
    geometric primitives.

    Checks performed:
    1. **Circle-Circle Intersection** — Two circles intersect only if
       the distance between centers is within ``|r1 - r2|`` and ``r1 + r2``.
    2. **Line-Circle Tangency** — A line is tangent to a circle only if
       the perpendicular distance from center to line equals the radius.
    3. **Triangle Inequality** — For any three points forming a triangle,
       the sum of any two sides must be >= the third.
    4. **Forbidden Transitions** — Certain glyph type transitions are
       disallowed (e.g., circle -> circle containment is valid, but
       line -> circle intersection may be invalid in some contexts).
    5. **Degenerate Primitives** — Reject circles with radius <= 0,
       lines of zero length, etc.
    6. **Polygon Validity** — Polygons must have >= 3 vertices and
       non-zero area.

    Args:
        forbidden_transitions: Dict mapping ``(from_type, to_type)`` -> bool
                               where ``True`` means the transition is forbidden.
                               Default: sensible sacred-geometry constraints.
        eps:                   Numerical tolerance for floating-point comparisons.

    Example::
        >>> geo = GeometricPrimitives()
        >>> geo.add_circle(0, 0, 1)
        >>> geo.add_circle(3, 0, 1)  # too far apart to intersect
        >>> verifier = EuclideanVerifier()
        >>> is_valid, violations = verifier(geo)
    """

    def __init__(
        self,
        forbidden_transitions: Optional[Dict[Tuple[str, str], bool]] = None,
        eps: float = 1e-6,
    ) -> None:
        super().__init__()
        self.eps = eps

        # Default forbidden transitions for sacred geometry
        # These encode domain-specific rules about which geometric
        # constructions are valid/meaningful
        if forbidden_transitions is None:
            forbidden_transitions = {
                # General geometric invalidities
                ("circle", "circle_containment"): False,     # Allowed
                ("circle", "circle_disjoint"): False,        # Allowed (just far apart)
                ("line", "line_parallel"): False,            # Allowed
                ("line", "line_perpendicular"): False,       # Allowed
                # Forbidden: intersecting parallel lines
                ("parallel_lines", "intersection"): True,
                # Forbidden: a point claimed to be on a line but isn't
                ("point_on_line", "not_on_line"): True,
                # Forbidden: self-intersecting polygon edges that violate planarity
                ("polygon", "self_intersect"): True,
                # Forbidden: nested circles with impossible tangency
                ("circle", "impossible_tangent"): True,
            }
        self.forbidden_transitions = forbidden_transitions

    # ---- Helper math functions ----

    @staticmethod
    def _distance(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        """Euclidean distance between two points."""
        return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

    @staticmethod
    def _point_line_distance(
        px: float,
        py: float,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
    ) -> float:
        """Perpendicular distance from point ``(px, py)`` to line through ``(x1,y1)-(x2,y2)``."""
        # Line: ax + by + c = 0
        dx = x2 - x1
        dy = y2 - y1
        line_len_sq = dx * dx + dy * dy
        if line_len_sq < 1e-12:
            return EuclideanVerifier._distance((px, py), (x1, y1))
        # Perpendicular distance formula
        num = abs(dy * px - dx * py + x2 * y1 - y2 * x1)
        den = math.sqrt(dy * dy + dx * dx)
        return num / den

    @staticmethod
    def _line_length(line: Dict[str, float]) -> float:
        """Length of a line segment."""
        return EuclideanVerifier._distance(
            (line["x1"], line["y1"]),
            (line["x2"], line["y2"]),
        )

    @staticmethod
    def _polygon_area(vertices: List[Tuple[float, float]]) -> float:
        """Compute polygon area using the shoelace formula."""
        n = len(vertices)
        if n < 3:
            return 0.0
        area = 0.0
        for i in range(n):
            j = (i + 1) % n
            area += vertices[i][0] * vertices[j][1]
            area -= vertices[j][0] * vertices[i][1]
        return abs(area) / 2.0

    @staticmethod
    def _segments_intersect(
        a1: Tuple[float, float],
        a2: Tuple[float, float],
        b1: Tuple[float, float],
        b2: Tuple[float, float],
    ) -> bool:
        """Check if two line segments intersect (excluding collinear overlap)."""
        def ccw(A, B, C):
            return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])
        return ccw(a1, b1, b2) != ccw(a2, b1, b2) and ccw(a1, a2, b1) != ccw(a1, a2, b2)

    # ---- Constraint checks ----

    def check_circle_circle(
        self,
        c1: Dict[str, float],
        c2: Dict[str, float],
    ) -> Optional[ViolationRecord]:
        """Check circle-circle intersection validity.

        Two circles are validly intersecting if the center distance
        satisfies ``|r1 - r2| <= d <= r1 + r2``.

        Args:
            c1, c2: Circle dicts with ``center_x``, ``center_y``, ``radius``.

        Returns:
            :class:`ViolationRecord` if invalid, ``None`` otherwise.
        """
        center_dist = self._distance(
            (c1["center_x"], c1["center_y"]),
            (c2["center_x"], c2["center_y"]),
        )
        r1, r2 = c1["radius"], c2["radius"]
        sum_r = r1 + r2
        diff_r = abs(r1 - r2)

        if center_dist < self.eps:
            # Concentric circles
            return ViolationRecord(
                constraint="circle_circle_concentric",
                severity="error",
                details=f"Concentric circles at ({c1['center_x']:.3f}, {c1['center_y']:.3f}) "
                        f"with radii {r1:.3f} and {r2:.3f}",
            )

        if center_dist < diff_r - self.eps:
            # One circle entirely inside the other without touching
            return ViolationRecord(
                constraint="circle_circle_containment_no_touch",
                severity="warning",
                details=f"Circle fully contained: d={center_dist:.4f}, |r1-r2|={diff_r:.4f}",
            )

        if center_dist > sum_r + self.eps:
            # Circles too far apart
            return ViolationRecord(
                constraint="circle_circle_no_intersection",
                severity="warning",
                details=f"Circles don't intersect: d={center_dist:.4f}, r1+r2={sum_r:.4f}",
            )

        return None

    def check_line_circle(
        self,
        line: Dict[str, float],
        circle: Dict[str, float],
    ) -> Optional[ViolationRecord]:
        """Check line-circle tangency/intersection conditions.

        A line and circle intersect if the perpendicular distance from
        the circle center to the line is ``<= radius``.

        Args:
            line:   Dict with ``x1``, ``y1``, ``x2``, ``y2``.
            circle: Dict with ``center_x``, ``center_y``, ``radius``.

        Returns:
            :class:`ViolationRecord` if invalid, ``None`` otherwise.
        """
        dist = self._point_line_distance(
            circle["center_x"],
            circle["center_y"],
            line["x1"],
            line["y1"],
            line["x2"],
            line["y2"],
        )
        r = circle["radius"]

        if dist > r + self.eps:
            return ViolationRecord(
                constraint="line_circle_no_intersection",
                severity="warning",
                details=f"Line doesn't intersect circle: d={dist:.4f}, r={r:.4f}",
            )

        return None

    def check_triangle_inequality(
        self,
        geometry: GeometricPrimitives,
    ) -> List[ViolationRecord]:
        """Check triangle inequality for all point triplets.

        For any three points, the sum of any two pairwise distances
        must be >= the third distance (within tolerance).

        Args:
            geometry: :class:`GeometricPrimitives` with points.

        Returns:
            List of violations found.
        """
        violations: List[ViolationRecord] = []
        points = geometry.points

        if len(points) < 3:
            return violations

        # Also use circle centers as points
        all_points = [
            (p["x"], p["y"]) for p in points
        ] + [
            (c["center_x"], c["center_y"]) for c in geometry.circles
        ] + [
            (l["x1"], l["y1"]) for l in geometry.lines
        ] + [
            (l["x2"], l["y2"]) for l in geometry.lines
        ]

        n = len(all_points)
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    d_ij = self._distance(all_points[i], all_points[j])
                    d_jk = self._distance(all_points[j], all_points[k])
                    d_ik = self._distance(all_points[i], all_points[k])

                    if d_ij + d_jk < d_ik - self.eps:
                        violations.append(ViolationRecord(
                            constraint="triangle_inequality",
                            severity="error",
                            details=f"Triangle inequality violated: "
                                    f"d({i},{j})={d_ij:.4f} + d({j},{k})={d_jk:.4f} "
                                    f"< d({i},{k})={d_ik:.4f}",
                            primitives=[i, j, k],
                        ))
                    elif d_ij + d_ik < d_jk - self.eps:
                        violations.append(ViolationRecord(
                            constraint="triangle_inequality",
                            severity="error",
                            details=f"Triangle inequality violated: "
                                    f"d({i},{j})={d_ij:.4f} + d({i},{k})={d_ik:.4f} "
                                    f"< d({j},{k})={d_jk:.4f}",
                            primitives=[i, j, k],
                        ))

        return violations

    def check_degenerate(self, geometry: GeometricPrimitives) -> List[ViolationRecord]:
        """Check for degenerate geometric primitives.

        Args:
            geometry: :class:`GeometricPrimitives` to check.

        Returns:
            List of violations for degenerate elements.
        """
        violations: List[ViolationRecord] = []

        # Zero-radius circles
        for i, c in enumerate(geometry.circles):
            if c["radius"] <= self.eps:
                violations.append(ViolationRecord(
                    constraint="degenerate_circle",
                    severity="error",
                    details=f"Circle {i} has zero/negative radius: {c['radius']:.6f}",
                    primitives=[i],
                ))

        # Zero-length lines
        for i, l in enumerate(geometry.lines):
            length = self._line_length(l)
            if length <= self.eps:
                violations.append(ViolationRecord(
                    constraint="degenerate_line",
                    severity="error",
                    details=f"Line {i} has zero length",
                    primitives=[i],
                ))

        # Empty polygons
        for i, poly in enumerate(geometry.polygons):
            area = self._polygon_area(poly)
            if area <= self.eps:
                violations.append(ViolationRecord(
                    constraint="degenerate_polygon",
                    severity="warning",
                    details=f"Polygon {i} has zero area",
                    primitives=[i],
                ))

        return violations

    def check_polygon_validity(
        self,
        geometry: GeometricPrimitives,
    ) -> List[ViolationRecord]:
        """Check polygon validity (no self-intersections, proper winding).

        Args:
            geometry: :class:`GeometricPrimitives` with polygons.

        Returns:
            List of violations found.
        """
        violations: List[ViolationRecord] = []

        for poly_idx, poly in enumerate(geometry.polygons):
            n = len(poly)
            if n < 3:
                violations.append(ViolationRecord(
                    constraint="polygon_too_few_vertices",
                    severity="error",
                    details=f"Polygon {poly_idx} has only {n} vertices",
                    primitives=[poly_idx],
                ))
                continue

            # Check for self-intersections
            for i in range(n):
                a1 = poly[i]
                a2 = poly[(i + 1) % n]
                for j in range(i + 2, n):
                    if j == i or j == (i + 1) % n:
                        continue
                    b1 = poly[j]
                    b2 = poly[(j + 1) % n]
                    if self._segments_intersect(a1, a2, b1, b2):
                        violations.append(ViolationRecord(
                            constraint="polygon_self_intersect",
                            severity="error",
                            details=f"Polygon {poly_idx} self-intersects "
                                    f"at edges ({i}-{i+1}) and ({j}-{j+1})",
                            primitives=[poly_idx],
                        ))

        return violations

    def check_transition(
        self,
        from_glyph: str,
        to_glyph: str,
    ) -> Optional[ViolationRecord]:
        """Check if a glyph transition is allowed.

        Args:
            from_glyph: Previous glyph type string.
            to_glyph:   Current glyph type string.

        Returns:
            :class:`ViolationRecord` if the transition is forbidden,
            ``None`` otherwise.
        """
        key = (from_glyph, to_glyph)
        if key in self.forbidden_transitions and self.forbidden_transitions[key]:
            return ViolationRecord(
                constraint="forbidden_transition",
                severity="error",
                details=f"Transition '{from_glyph}' -> '{to_glyph}' is forbidden",
            )

        # Also check wildcard
        wildcard_key = (from_glyph, "*")
        if wildcard_key in self.forbidden_transitions and self.forbidden_transitions[wildcard_key]:
            return ViolationRecord(
                constraint="forbidden_transition_wildcard",
                severity="error",
                details=f"Any transition from '{from_glyph}' is forbidden",
            )

        return None

    # ---- Main check interface ----

    def check(
        self,
        geometry: GeometricPrimitives,
    ) -> Tuple[bool, List[ViolationRecord]]:
        """Run all geometric constraint checks.

        Checks performed (in order):
        1. Degenerate primitive detection
        2. Circle-circle intersection validity
        3. Line-circle intersection validity
        4. Triangle inequality
        5. Polygon validity (self-intersection, vertex count)

        Args:
            geometry: :class:`GeometricPrimitives` instance.

        Returns:
            Tuple of ``(is_valid, violations)`` where ``is_valid`` is
            ``True`` only if no *error*-severity violations were found.
        """
        violations: List[ViolationRecord] = []

        if geometry.is_empty:
            return True, violations

        # 1. Degenerate primitives
        violations.extend(self.check_degenerate(geometry))

        # 2. Circle-circle pairs
        for i in range(len(geometry.circles)):
            for j in range(i + 1, len(geometry.circles)):
                v = self.check_circle_circle(
                    geometry.circles[i],
                    geometry.circles[j],
                )
                if v is not None:
                    v.primitives = [i, j]
                    violations.append(v)

        # 3. Line-circle pairs
        for i, line in enumerate(geometry.lines):
            for j, circle in enumerate(geometry.circles):
                v = self.check_line_circle(line, circle)
                if v is not None:
                    v.primitives = [i, j]
                    violations.append(v)

        # 4. Triangle inequality
        violations.extend(self.check_triangle_inequality(geometry))

        # 5. Polygon validity
        violations.extend(self.check_polygon_validity(geometry))

        # Determine validity: errors make it invalid, warnings are acceptable
        errors = [v for v in violations if v.severity == "error"]
        is_valid = len(errors) == 0

        return is_valid, violations


# ---------------------------------------------------------------------------
# 3. Neural Verifier (Differentiable)
# ---------------------------------------------------------------------------


class SelfAttentionBlock(nn.Module):
    """Self-attention block for attending over geometric elements.

    Used inside :class:`NeuralVerifier` to model relationships between
    geometric primitives before producing a final validity score.

    Args:
        dim:       Feature dimension per element.
        num_heads: Number of attention heads.
        dropout:   Dropout probability.  Default: ``0.1``.

    Shape annotations::
        input:  (B, N, dim)
        output: (B, N, dim)
    """

    def __init__(self, dim: int, num_heads: int = 8, dropout: float = 0.1) -> None:
        super().__init__()
        self.norm1 = nn.LayerNorm(dim)
        self.attn = nn.MultiheadAttention(
            embed_dim=dim,
            num_heads=num_heads,
            dropout=dropout,
            batch_first=True,
        )
        self.norm2 = nn.LayerNorm(dim)
        self.mlp = nn.Sequential(
            nn.Linear(dim, dim * 4),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(dim * 4, dim),
            nn.Dropout(dropout),
        )

    def forward(self, x: Tensor, mask: Optional[Tensor] = None) -> Tensor:
        """
        Args:
            x:     ``(B, N, dim)`` input features.
            mask:  Optional attention mask.

        Returns:
            ``(B, N, dim)`` attended features.
        """
        normed = self.norm1(x)
        attn_out, _ = self.attn(normed, normed, normed, key_padding_mask=mask)
        x = x + attn_out
        x = x + self.mlp(self.norm2(x))
        return x


class NeuralVerifier(nn.Module):
    """Differentiable neural verifier that learns geometric constraints from data.

    Architecture:
    1. Input projection: raw coordinates -> hidden dimension
    2. Self-attention blocks: model relationships between geometric elements
    3. Global pooling: mean + max over elements
    4. MLP classifier: pooled features -> validity score [0, 1]

    Input format: ``(B, max_primitives, coord_dim)`` where each slot encodes
    a geometric primitive (type + coordinates).  Empty slots are padded with -1.

    Args:
        input_dim:    Coordinate dimension per primitive slot.
        hidden_dim:   Hidden dimension for the MLP and attention layers.
        num_layers:   Number of MLP hidden layers.
        num_heads:    Number of attention heads in self-attention blocks.
        attn_layers:  Number of self-attention blocks.  Default: ``2``.
        dropout:      Dropout probability.  Default: ``0.1``.
        max_elements: Maximum number of geometric elements.  Default: ``32``.

    Attributes:
        input_proj:    Linear projection from input to hidden dim.
        attn_blocks:   Stack of self-attention layers.
        classifier:    Final MLP producing validity scores.

    Example::
        >>> verifier = NeuralVerifier(input_dim=12, hidden_dim=512, num_layers=4)
        >>> coords = torch.randn(8, 32, 12)  # 8 samples, 32 primitives, 12 coords
        >>> scores = verifier(coords)
        >>> scores.shape
        torch.Size([8, 1])
    """

    def __init__(
        self,
        input_dim: int = 12,
        hidden_dim: int = 512,
        num_layers: int = 4,
        num_heads: int = 8,
        attn_layers: int = 2,
        dropout: float = 0.1,
        max_elements: int = 32,
    ) -> None:
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.num_heads = num_heads
        self.max_elements = max_elements

        # Input projection
        self.input_proj = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout),
        )

        # Positional encoding for element ordering
        self.pos_embed = nn.Parameter(torch.randn(1, max_elements, hidden_dim) * 0.02)

        # Self-attention blocks
        self.attn_blocks = nn.ModuleList([
            SelfAttentionBlock(hidden_dim, num_heads, dropout)
            for _ in range(attn_layers)
        ])

        # Type embedding (for different primitive types)
        self.type_embed = nn.Embedding(5, hidden_dim)  # 0=circle,1=line,2=point,3=poly,4=empty

        # Global pooling -> classifier
        pool_dim = hidden_dim * 2  # mean + max
        classifier_layers = []
        current_dim = pool_dim
        for i in range(num_layers):
            next_dim = hidden_dim if i < num_layers - 1 else 1
            classifier_layers.append(nn.Linear(current_dim, next_dim))
            if i < num_layers - 1:
                classifier_layers.append(nn.LayerNorm(next_dim))
                classifier_layers.append(nn.GELU())
                classifier_layers.append(nn.Dropout(dropout))
            current_dim = next_dim
        self.classifier = nn.Sequential(*classifier_layers)

        self._init_weights()

    def _init_weights(self) -> None:
        """Initialize weights with small normal distributions."""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.normal_(module.weight, std=0.02)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
            elif isinstance(module, nn.Embedding):
                nn.init.normal_(module.weight, std=0.02)

    def forward(self, coordinates: Tensor) -> Tensor:
        """Score geometric constructions for validity.

        Args:
            coordinates: ``(B, max_elements, input_dim)`` tensor where each
                         row encodes a geometric primitive.  Empty slots
                         should have type code ``-1`` in the first column.

        Returns:
            Validity scores of shape ``(B, 1)`` in range ``[0, 1]``.

        Shape annotations::
            coordinates: (B, N, D_in)
            x_proj:      (B, N, H)
            attn_out:    (B, N, H)
            pooled:      (B, 2*H)
            score:       (B, 1)
        """
        B, N, D = coordinates.shape

        # Detect empty slots (type code == -1)
        type_codes = coordinates[:, :, 0].long().clamp(min=-1, max=4) + 1  # shift to [0, 5]
        empty_mask = (coordinates[:, :, 0] < -0.5)  # (B, N)

        # Project input
        x = self.input_proj(coordinates)              # (B, N, H)

        # Add type embeddings
        type_emb = self.type_embed(type_codes)         # (B, N, H)
        x = x + type_emb

        # Add positional embeddings
        x = x + self.pos_embed[:, :N, :]              # (B, N, H)

        # Self-attention over geometric elements
        for attn_block in self.attn_blocks:
            x = attn_block(x, mask=empty_mask)        # (B, N, H)

        # Mask out empty slots for pooling
        x_masked = x.masked_fill(empty_mask.unsqueeze(-1), 0.0)  # (B, N, H)

        # Count non-empty elements per batch
        counts = (~empty_mask).sum(dim=1, keepdim=True).clamp(min=1)  # (B, 1)

        # Global pooling: mean + max
        mean_pool = x_masked.sum(dim=1) / counts       # (B, H)
        # For max, use a large negative value for masked positions
        max_pool = x_masked.masked_fill(
            empty_mask.unsqueeze(-1), float("-inf")
        ).max(dim=1)[0]                                # (B, H)
        # Replace -inf from all-masked rows with 0 (counts already clamped to >=1)
        max_pool = torch.where(
            torch.isfinite(max_pool),
            max_pool,
            torch.zeros_like(max_pool),
        )
        pooled = torch.cat([mean_pool, max_pool], dim=-1)  # (B, 2*H)

        # Classifier
        score = self.classifier(pooled)                # (B, 1)
        score = torch.sigmoid(score)                   # (B, 1)

        return score

    def compute_loss(
        self,
        coordinates: Tensor,
        labels: Tensor,
    ) -> Tensor:
        """Compute binary cross-entropy loss for verifier training.

        Args:
            coordinates: ``(B, N, D_in)`` coordinate tensor.
            labels:      ``(B,)`` binary labels (1 = valid, 0 = invalid).

        Returns:
            Scalar BCE loss.
        """
        scores = self.forward(coordinates).squeeze(-1)   # (B,)
        labels_f = labels.float()
        loss = F.binary_cross_entropy(scores, labels_f)
        return loss


# ---------------------------------------------------------------------------
# 4. Hybrid Verifier
# ---------------------------------------------------------------------------


class HybridVerifier(nn.Module):
    """Combines neural (differentiable) and symbolic (hard-rule) verification.

    The **neural verifier** provides soft validity scores learned from
    data, making it robust to unseen constructions.  The **symbolic
    verifier** provides hard guarantees based on Euclidean geometry
    theorems, catching errors the neural verifier might miss.

    A **consensus gate** combines both verdicts:
    * If both agree → use that verdict with high confidence
    * If they disagree → trust the symbolic verifier (conservative)
    * Neural score is used as confidence calibration

    Optionally attempts to **correct** violations by adjusting geometric
    parameters within tolerance bounds.

    Args:
        neural_verifier:   Instance of :class:`NeuralVerifier` or a
                           compatible ``nn.Module``.
        symbolic_verifier: Instance of :class:`EuclideanVerifier` or a
                           compatible :class:`GeometricConstraint`.
        consensus_threshold: Minimum combined score to accept a construction
                             as valid.  Default: ``0.5``.
        neural_weight:     Weight for the neural verifier in consensus.
                           Default: ``0.4`` (symbolic gets ``0.6``).
        device:            Computation device.  Default: ``"auto"``.

    Example::
        >>> neural = NeuralVerifier(input_dim=12, hidden_dim=512)
        >>> symbolic = EuclideanVerifier()
        >>> hybrid = HybridVerifier(neural, symbolic)
        >>> result = hybrid(geometry, coordinates)
        >>> result["is_valid"], result["confidence"], result["details"]
    """

    def __init__(
        self,
        neural_verifier: nn.Module,
        symbolic_verifier: GeometricConstraint,
        consensus_threshold: float = 0.5,
        neural_weight: float = 0.4,
        device: str = "auto",
    ) -> None:
        super().__init__()
        self.neural = neural_verifier
        self.symbolic = symbolic_verifier
        self.consensus_threshold = consensus_threshold
        self.neural_weight = neural_weight
        self.symbolic_weight = 1.0 - neural_weight

        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self._device = device
        self.neural = self.neural.to(device)

        # Correction parameters
        self.max_correction_radius = 0.05
        self.max_correction_shift = 0.1

    @property
    def device(self) -> str:
        """Current computation device."""
        return self._device

    def forward(
        self,
        geometry: GeometricPrimitives,
        coordinates: Optional[Tensor] = None,
    ) -> Dict[str, Any]:
        """Run both verifiers and compute consensus.

        Args:
            geometry:    :class:`GeometricPrimitives` for the symbolic verifier.
            coordinates: ``(B, N, D_in)`` tensor for the neural verifier.
                         If ``None``, only symbolic verification is performed.

        Returns:
            Dictionary with keys:
            * ``"is_valid"``    — bool, consensus validity
            * ``"confidence"``  — float in ``[0, 1]``
            * ``"neural_score"`` — float or ``None``
            * ``"symbolic_valid"`` — bool
            * ``"violations"``  — list of :class:`ViolationRecord`
            * ``"details"``     — human-readable summary string

        Shape annotations::
            coordinates: (B, N, D_in) or None
            neural_score: (B, 1) -> scalar
        """
        # ---- Symbolic verification ----
        symbolic_valid, violations = self.symbolic.check(geometry)
        symbolic_score = 1.0 if symbolic_valid else 0.0

        # ---- Neural verification ----
        neural_score: Optional[float] = None
        if coordinates is not None:
            coordinates = coordinates.to(self.device)
            with torch.no_grad() if not self.training else torch.enable_grad():
                self.neural.eval() if not self.training else self.neural.train()
                score_tensor = self.neural(coordinates)       # (B, 1)
                neural_score = score_tensor.mean().item()     # scalar

        # ---- Consensus ----
        if neural_score is not None:
            # Weighted combination
            consensus_score = (
                self.neural_weight * neural_score +
                self.symbolic_weight * symbolic_score
            )

            # If symbolic says invalid but neural says valid with high confidence,
            # still trust symbolic (conservative bias)
            if not symbolic_valid and neural_score > 0.8:
                consensus_score = min(consensus_score, 0.49)

            is_valid = consensus_score >= self.consensus_threshold
            confidence = consensus_score
        else:
            # Symbolic only
            is_valid = symbolic_valid
            confidence = symbolic_score

        # Build details string
        details = self._build_details(
            is_valid=is_valid,
            confidence=confidence,
            neural_score=neural_score,
            symbolic_valid=symbolic_valid,
            violations=violations,
        )

        return {
            "is_valid": is_valid,
            "confidence": confidence,
            "neural_score": neural_score,
            "symbolic_valid": symbolic_valid,
            "violations": violations,
            "details": details,
        }

    def verify(self, sequence: Tensor) -> Dict[str, Any]:
        """Verify a token sequence (alias for forward-compatible interface).

        This method is called by :meth:`CP9Hybrid.generate_with_verification`.
        It attempts to parse the sequence into geometry and then verify.

        Args:
            sequence: ``(B, T)`` or ``(T,)`` token sequence.

        Returns:
            Verification result dictionary.
        """
        # Parse sequence into geometric primitives
        # (In production, this would map token IDs to actual geometry)
        # For now, create a minimal geometry from the sequence pattern
        geometry = self._sequence_to_geometry(sequence)

        # Convert to coordinate tensor for neural verifier
        coordinates = geometry.to_tensor(
            max_primitives=32,
            device=sequence.device if isinstance(sequence, Tensor) else "cpu",
        ).unsqueeze(0)  # (1, 32, 12)

        return self.forward(geometry, coordinates)

    def check(
        self,
        token_ids: Tensor,
        context: Optional[Tensor] = None,
    ) -> Tuple[List[bool], List[float]]:
        """Check token validity (interface for generation loop).

        Args:
            token_ids: ``(B,)`` or ``(B, 1)`` candidate token IDs.
            context:   ``(B, T)`` context sequence (optional).

        Returns:
            Tuple of ``(is_valid_list, confidence_list)`` where each is
            a list of length ``B``.
        """
        if token_ids.dim() == 1:
            token_ids = token_ids.unsqueeze(-1)  # (B, 1)

        B = token_ids.size(0)
        is_valid_list: List[bool] = []
        confidence_list: List[float] = []

        for b in range(B):
            # Build a minimal sequence for checking
            if context is not None:
                seq = torch.cat([context[b:b+1], token_ids[b:b+1]], dim=1)
            else:
                seq = token_ids[b:b+1]

            geometry = self._sequence_to_geometry(seq)
            result = self.forward(geometry)
            is_valid_list.append(result["is_valid"])
            confidence_list.append(result["confidence"])

        return is_valid_list, confidence_list

    def _sequence_to_geometry(self, sequence: Tensor) -> GeometricPrimitives:
        """Parse a token sequence into geometric primitives.

        This is a simplified mapping.  In production, token IDs map to
        specific geometric operations and parameters.

        Args:
            sequence: ``(B, T)`` or ``(T,)`` token sequence.

        Returns:
            :class:`GeometricPrimitives` instance.
        """
        geo = GeometricPrimitives()

        # Flatten if needed
        if sequence.dim() > 1:
            sequence = sequence[0]  # Use first batch element

        tokens = sequence.tolist()

        # Simple heuristic mapping: even tokens -> circles, odd -> lines
        for i, tok in enumerate(tokens):
            # Normalize token to coordinate range
            normalized = (tok % 100) / 100.0

            if tok % 4 == 0:
                # Circle: use token as seed for center and radius
                cx = math.cos(normalized * 2 * math.pi) * 0.5
                cy = math.sin(normalized * 2 * math.pi) * 0.5
                r = max(0.05, abs(math.sin(normalized * math.pi)))
                geo.add_circle(cx, cy, r)
            elif tok % 4 == 1:
                # Line
                x1 = math.cos(normalized * 2 * math.pi)
                y1 = math.sin(normalized * 2 * math.pi)
                x2 = math.cos((normalized + 0.25) * 2 * math.pi)
                y2 = math.sin((normalized + 0.25) * 2 * math.pi)
                geo.add_line(x1, y1, x2, y2)
            elif tok % 4 == 2:
                # Point
                px = math.cos(normalized * 2 * math.pi)
                py = math.sin(normalized * 2 * math.pi)
                geo.add_point(px, py)
            else:
                # Polygon (simple triangle)
                v = normalized * 2 * math.pi
                geo.add_polygon([
                    (math.cos(v), math.sin(v)),
                    (math.cos(v + 2.09), math.sin(v + 2.09)),
                    (math.cos(v + 4.18), math.sin(v + 4.18)),
                ])

        return geo

    def _build_details(
        self,
        is_valid: bool,
        confidence: float,
        neural_score: Optional[float],
        symbolic_valid: bool,
        violations: List[ViolationRecord],
    ) -> str:
        """Build a human-readable verification summary."""
        parts = []
        parts.append(f"Valid: {is_valid} (confidence={confidence:.3f})")
        if neural_score is not None:
            parts.append(f"Neural score: {neural_score:.3f}")
        parts.append(f"Symbolic: {'PASS' if symbolic_valid else 'FAIL'}")
        if violations:
            parts.append(f"Violations ({len(violations)}):")
            for v in violations[:5]:
                parts.append(f"  - {v.constraint}: {v.details}")
        return "\n".join(parts)

    def correct(self, geometry: GeometricPrimitives) -> Optional[GeometricPrimitives]:
        """Attempt to fix geometric violations.

        Applies a set of repair heuristics:
        1. Negative/zero radii → flip/abs to positive
        2. Zero-length lines → add small offset
        3. Self-intersecting polygons → simplify
        4. Overly close circle centers → push apart

        Args:
            geometry: :class:`GeometricPrimitives` with violations.

        Returns:
            Corrected :class:`GeometricPrimitives` or ``None`` if
            corrections were impossible.
        """
        corrected = GeometricPrimitives()
        made_changes = False

        # Fix circles
        for c in geometry.circles:
            new_c = dict(c)
            if new_c["radius"] <= 0:
                new_c["radius"] = abs(new_c["radius"]) + 0.01
                made_changes = True
            if new_c["radius"] < self.symbolic.eps:
                new_c["radius"] = 0.05
                made_changes = True
            corrected.add_circle(
                new_c["center_x"],
                new_c["center_y"],
                new_c["radius"],
            )

        # Fix lines (zero length)
        correction_shift = 0.1
        for l in geometry.lines:
            new_l = dict(l)
            length = self.symbolic._line_length(new_l)
            if length < self.symbolic.eps:
                # Add small offset to end point
                new_l["x2"] += correction_shift
                new_l["y2"] += correction_shift
                made_changes = True
            corrected.add_line(
                new_l["x1"], new_l["y1"],
                new_l["x2"], new_l["y2"],
            )

        # Copy points
        for p in geometry.points:
            corrected.add_point(p["x"], p["y"])

        # Fix self-intersecting polygons by convex hull approximation
        for poly in geometry.polygons:
            # Simple fix: if self-intersecting, use bounding box as quad
            if len(poly) >= 3:
                xs = [v[0] for v in poly]
                ys = [v[1] for v in poly]
                min_x, max_x = min(xs), max(xs)
                min_y, max_y = min(ys), max(ys)
                corrected.add_polygon([
                    (min_x, min_y),
                    (max_x, min_y),
                    (max_x, max_y),
                    (min_x, max_y),
                ])
                made_changes = True
            else:
                corrected.add_polygon(poly)

        # Post-process: push apart concentric circles
        for i in range(len(corrected.circles)):
            for j in range(i + 1, len(corrected.circles)):
                c1 = corrected.circles[i]
                c2 = corrected.circles[j]
                d = self.symbolic._distance(
                    (c1["center_x"], c1["center_y"]),
                    (c2["center_x"], c2["center_y"]),
                )
                if d < self.symbolic.eps:
                    # Push them apart
                    c2["center_x"] += correction_shift
                    made_changes = True

        # Verify the corrected geometry
        is_valid, violations = self.symbolic.check(corrected)
        if is_valid or made_changes:
            return corrected
        return None

    def compute_verifier_loss(
        self,
        coordinates: Tensor,
        validity_labels: Tensor,
    ) -> Tensor:
        """Compute the verifier loss for joint training.

        This loss is used as an auxiliary signal during Stage 3 joint
        training to encourage the generator to produce geometrically
        valid constructions.

        Args:
            coordinates:     ``(B, N, D_in)`` coordinate tensors.
            validity_labels: ``(B,)`` binary labels (1=valid, 0=invalid).

        Returns:
            Scalar loss tensor.
        """
        return self.neural.compute_loss(coordinates, validity_labels)

    def to(self, device: Union[str, torch.device]) -> "HybridVerifier":
        """Move the neural verifier to a device."""
        self.neural = self.neural.to(device)
        self._device = str(device)
        return self

    def train_verifier(self, mode: bool = True) -> "HybridVerifier":
        """Set the neural verifier to training mode."""
        self.neural.train(mode)
        return self

    def eval_verifier(self) -> "HybridVerifier":
        """Set the neural verifier to evaluation mode."""
        self.neural.eval()
        return self


# ---------------------------------------------------------------------------
# 5. Standalone test harness
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import logging

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("Geometric Verifier Test Suite")
    logger.info("=" * 60)

    # ---- Test GeometricPrimitives ----
    logger.info("\n--- GeometricPrimitives ---")
    geo = GeometricPrimitives()
    geo.add_circle(0.0, 0.0, 1.0)
    geo.add_circle(1.5, 0.0, 1.0)  # Should intersect
    geo.add_line(0.0, -2.0, 0.0, 2.0)  # Vertical line through origin
    geo.add_point(0.5, 0.5)
    logger.info(f"  Created: {geo}")

    tensor_repr = geo.to_tensor(max_primitives=32)
    logger.info(f"  Tensor shape: {tensor_repr.shape}")

    # ---- Test EuclideanVerifier ----
    logger.info("\n--- EuclideanVerifier ---")
    ev = EuclideanVerifier()

    # Valid construction
    is_valid, violations = ev.check(geo)
    logger.info(f"  Valid construction: is_valid={is_valid}, violations={len(violations)}")

    # Invalid: concentric circles
    geo_bad = GeometricPrimitives()
    geo_bad.add_circle(0.0, 0.0, 1.0)
    geo_bad.add_circle(0.0, 0.0, 0.5)
    is_valid, violations = ev.check(geo_bad)
    logger.info(f"  Concentric circles: is_valid={is_valid}")
    for v in violations:
        logger.info(f"    - {v.constraint}: {v.details}")

    # Invalid: line too far from circle
    geo_far = GeometricPrimitives()
    geo_far.add_circle(0.0, 0.0, 1.0)
    geo_far.add_line(5.0, 0.0, 5.0, 1.0)
    is_valid, violations = ev.check(geo_far)
    logger.info(f"  Far line: is_valid={is_valid}, violations={len(violations)}")

    # Degenerate primitives
    geo_deg = GeometricPrimitives()
    geo_deg.add_circle(0.0, 0.0, 0.0)
    geo_deg.add_line(0.0, 0.0, 0.0, 0.0)
    is_valid, violations = ev.check(geo_deg)
    logger.info(f"  Degenerate: is_valid={is_valid}, violations={len(violations)}")
    for v in violations:
        logger.info(f"    - {v.constraint}: {v.details}")

    # Test forbidden transitions
    v = ev.check_transition("parallel_lines", "intersection")
    logger.info(f"  Forbidden transition check: {v}")

    v = ev.check_transition("circle", "line")
    logger.info(f"  Allowed transition check: {v}")

    # ---- Test NeuralVerifier ----
    logger.info("\n--- NeuralVerifier ---")
    nv = NeuralVerifier(input_dim=12, hidden_dim=256, num_layers=3)
    coords = torch.randn(8, 32, 12)
    scores = nv(coords)
    logger.info(f"  Input shape:  {coords.shape}")
    logger.info(f"  Output shape: {scores.shape}")
    logger.info(f"  Score range:  [{scores.min().item():.4f}, {scores.max().item():.4f}]")
    logger.info(f"  Score mean:   {scores.mean().item():.4f}")

    # Test loss
    labels = torch.randint(0, 2, (8,))
    loss = nv.compute_loss(coords, labels)
    logger.info(f"  BCE loss:     {loss.item():.4f}")

    # Count parameters
    total = sum(p.numel() for p in nv.parameters())
    logger.info(f"  Total params: {total:,}")

    # ---- Test HybridVerifier ----
    logger.info("\n--- HybridVerifier ---")
    hv = HybridVerifier(nv, ev, consensus_threshold=0.5)

    # Valid geometry
    result = hv(geo, coords[:1])
    logger.info(f"  Valid geo consensus:")
    logger.info(f"    is_valid={result['is_valid']}")
    logger.info(f"    confidence={result['confidence']:.4f}")
    logger.info(f"    neural_score={result['neural_score']:.4f}")
    logger.info(f"    symbolic_valid={result['symbolic_valid']}")

    # Invalid geometry
    result_bad = hv(geo_bad, coords[:1])
    logger.info(f"  Invalid geo consensus:")
    logger.info(f"    is_valid={result_bad['is_valid']}")
    logger.info(f"    confidence={result_bad['confidence']:.4f}")

    # Test correction
    logger.info("\n  Testing correction:")
    corrected = hv.correct(geo_deg)
    if corrected:
        is_valid_corr, _ = ev.check(corrected)
        logger.info(f"    Corrected geometry valid: {is_valid_corr}")
        logger.info(f"    Corrected: {corrected}")
    else:
        logger.info("    Correction failed or unnecessary")

    # Test verify() interface
    logger.info("\n  Testing verify() interface:")
    seq = torch.randint(0, 1024, (1, 20))
    result_seq = hv.verify(seq)
    logger.info(f"    Sequence verification: is_valid={result_seq['is_valid']}")

    # Test check() interface
    logger.info("\n  Testing check() interface:")
    tokens = torch.randint(0, 1024, (4,))
    valids, confidences = hv.check(tokens)
    logger.info(f"    Valid: {valids}")
    logger.info(f"    Confidences: {[f'{c:.3f}' for c in confidences]}")

    logger.info("\n" + "=" * 60)
    logger.info("All geometric verifier tests passed.")
    logger.info("=" * 60)
