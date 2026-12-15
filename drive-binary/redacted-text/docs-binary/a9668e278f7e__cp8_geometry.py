#!/usr/bin/env python3
"""
CP8 Formation Geometry Extractor
================================
Pass 0–1 of the CP8 Morphology Pipeline.

Extracts canonical geometric primitives (circles, rings, centroids, outlines,
bounding boxes) from aerial imagery of geometric formations. Output is a
structured, versioned dict ready for downstream graph construction,
fingerprinting, and cross-formation comparison.

Usage:
    from cp8_geometry import analyze_image
    result = analyze_image("milk_hill_2001.jpg", pixel_resolution_m=0.12)
    print(result["measurements"]["circles"])
    json.dump(result, open("milk_hill.json", "w"), indent=2)

Architecture:
    Browser UI  →  Python Analysis API  →  Geometry Engine  →  JSON Result  →  Browser Viz
"""

from __future__ import annotations

import json
import math
import os
import warnings
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.fft import rfft, rfftfreq
from skimage import measure
from skimage.filters import threshold_otsu, threshold_sauvola
from skimage.morphology import binary_closing, binary_opening, remove_small_objects


# ─────────────────────────────────────────────────────────────────────────────
# Configuration & versioning
# ─────────────────────────────────────────────────────────────────────────────

__version__ = "1.0.0"
__schema__ = "cp8.geometry.measurements.v1.1"

DEFAULT_CONFIG = {
    "pixel_resolution_m": None,          # metres per pixel (e.g. 0.12 for aerial)
    "grayscale": True,
    "denoise_strength": 10,              # h parameter for fastNlMeansDenoising
    "threshold_method": "otsu",            # "otsu" | "sauvola" | "adaptive"
    "morphology": ["close", "fill_holes", "remove_small"],
    "min_object_area_px": 50,
    "circle_detection": "hough",           # "hough" | "contour" | "both"
    "hough_dp": 1.2,
    "hough_min_dist": 20,
    "hough_param1": 100,                 # Canny upper threshold
    "hough_param2": 30,                # accumulator threshold
    "hough_min_radius": 5,
    "hough_max_radius": 0,             # 0 = auto (half min dimension)
    "ring_concentric_tolerance": 0.15,   # fraction of radius
    "ring_min_circles": 2,
    "symmetry_fft_threshold": 0.35,      # peak / mean ratio for harmonic detection
    "rotation_applied_deg": 0.0,
    "manual_edits": False,
}


# ─────────────────────────────────────────────────────────────────────────────
# Data structures
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Circle:
    """A detected circle with real-world units if resolution is known."""
    x_px: float
    y_px: float
    r_px: float
    x_m: Optional[float] = None
    y_m: Optional[float] = None
    r_m: Optional[float] = None
    confidence: float = 1.0              # detection confidence (0–1)
    source: str = "hough"                # "hough" | "contour"

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Ring:
    """A concentric ring: a set of circles sharing approximately the same centre."""
    center_x_px: float
    center_y_px: float
    center_x_m: Optional[float] = None
    center_y_m: Optional[float] = None
    radii_px: List[float] = field(default_factory=list)
    radii_m: List[float] = field(default_factory=list)
    count: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Centroid:
    """A centroid of a connected component or detected primitive."""
    x_px: float
    y_px: float
    x_m: Optional[float] = None
    y_m: Optional[float] = None
    area_px: float = 0.0
    label: str = "component"

    def to_dict(self) -> dict:
        return asdict(self)


# ─────────────────────────────────────────────────────────────────────────────
# Core engine
# ─────────────────────────────────────────────────────────────────────────────

class GeometryEngine:
    """
    Extracts circles, rings, centroids, outlines, and symmetry from a single
    grayscale or RGB image.  Every parameter used is recorded in the
    provenance block so the exact pipeline can be reproduced.
    """

    def __init__(self, image_path: str, config: Optional[Dict[str, Any]] = None):
        self.path = Path(image_path)
        self.cfg = {**DEFAULT_CONFIG, **(config or {})}
        self.img_bgr: Optional[np.ndarray] = None
        self.img_gray: Optional[np.ndarray] = None
        self.mask: Optional[np.ndarray] = None
        self.circles: List[Circle] = []
        self.rings: List[Ring] = []
        self.centroids: List[Centroid] = []
        self.outline: List[Tuple[float, float]] = []
        self.bounding_box: Dict[str, Any] = {}
        self.symmetry_order: Optional[int] = None
        self.symmetry_score: float = 0.0
        self.quality: Dict[str, Any] = {}

    # ── Loading & preprocessing ───────────────────────────────────────────

    def load(self) -> "GeometryEngine":
        """Load image and convert to grayscale."""
        if not self.path.exists():
            raise FileNotFoundError(f"Image not found: {self.path}")
        self.img_bgr = cv2.imread(str(self.path), cv2.IMREAD_COLOR)
        if self.img_bgr is None:
            raise ValueError(f"OpenCV could not read {self.path}")
        if self.cfg["grayscale"]:
            self.img_gray = cv2.cvtColor(self.img_bgr, cv2.COLOR_BGR2GRAY)
        else:
            self.img_gray = self.img_bgr.copy()
        # Optional denoise
        if self.cfg["denoise_strength"] > 0:
            self.img_gray = cv2.fastNlMeansDenoising(
                self.img_gray, None,
                h=self.cfg["denoise_strength"],
                templateWindowSize=7,
                searchWindowSize=21
            )
        return self

    def segment(self) -> "GeometryEngine":
        """Threshold → binary mask → morphology."""
        if self.img_gray is None:
            raise RuntimeError("Call load() before segment()")
        gray = self.img_gray.astype(np.float64)
        method = self.cfg["threshold_method"].lower()
        if method == "otsu":
            thresh = threshold_otsu(gray)
            binary = gray > thresh
        elif method == "sauvola":
            thresh = threshold_sauvola(gray, window_size=25)
            binary = gray > thresh
        elif method == "adaptive":
            binary = cv2.adaptiveThreshold(
                self.img_gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            ) > 0
        else:
            raise ValueError(f"Unknown threshold method: {method}")
        # Invert so formation is foreground (white on black)
        # Heuristic: if mean of binary > 0.5, invert
        if binary.mean() > 0.5:
            binary = ~binary
        # Morphology
        for op in self.cfg["morphology"]:
            if op == "close":
                binary = binary_closing(binary, footprint=np.ones((3, 3)))
            elif op == "open":
                binary = binary_opening(binary, footprint=np.ones((3, 3)))
            elif op == "fill_holes":
                binary = ndimage.binary_fill_holes(binary)
            elif op == "remove_small":
                binary = remove_small_objects(binary, min_size=self.cfg["min_object_area_px"])
        self.mask = binary.astype(np.uint8) * 255
        return self

    # ── Circle detection ────────────────────────────────────────────────────

    def detect_circles(self) -> "GeometryEngine":
        """Run HoughCircles and/or contour-based circle fitting."""
        if self.mask is None:
            raise RuntimeError("Call segment() before detect_circles()")
        mode = self.cfg["circle_detection"]
        h_circles: List[Circle] = []
        c_circles: List[Circle] = []

        if mode in ("hough", "both"):
            h_circles = self._hough_circles()
        if mode in ("contour", "both"):
            c_circles = self._contour_circles()

        # Merge: prefer Hough when both detect same circle (IOU > 0.7)
        self.circles = self._merge_circles(h_circles, c_circles)
        self.circles.sort(key=lambda c: c.r_px, reverse=True)
        return self

    def _hough_circles(self) -> List[Circle]:
        gray = self.img_gray
        h, w = gray.shape[:2]
        max_r = self.cfg["hough_max_radius"] or min(h, w) // 2
        circles_cv = cv2.HoughCircles(
            gray, cv2.HOUGH_GRADIENT,
            dp=self.cfg["hough_dp"],
            minDist=self.cfg["hough_min_dist"],
            param1=self.cfg["hough_param1"],
            param2=self.cfg["hough_param2"],
            minRadius=self.cfg["hough_min_radius"],
            maxRadius=max_r
        )
        out: List[Circle] = []
        if circles_cv is None:
            return out
        circles_cv = np.uint16(np.around(circles_cv[0]))
        for x, y, r in circles_cv:
            out.append(self._make_circle(float(x), float(y), float(r), "hough"))
        return out

    def _contour_circles(self) -> List[Circle]:
        contours, _ = cv2.findContours(self.mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        out: List[Circle] = []
        for cnt in contours:
            if len(cnt) < 5:
                continue
            area = cv2.contourArea(cnt)
            if area < self.cfg["min_object_area_px"]:
                continue
            (x, y), radius = cv2.minEnclosingCircle(cnt)
            # Fit confidence: area_ratio = contour_area / (pi * r^2)
            circle_area = math.pi * radius ** 2
            confidence = min(1.0, area / circle_area) if circle_area > 0 else 0.0
            out.append(self._make_circle(x, y, radius, "contour", confidence))
        return out

    def _make_circle(self, x: float, y: float, r: float, source: str,
                     confidence: float = 1.0) -> Circle:
        res = self.cfg.get("pixel_resolution_m")
        return Circle(
            x_px=x, y_px=y, r_px=r,
            x_m=x * res if res else None,
            y_m=y * res if res else None,
            r_m=r * res if res else None,
            confidence=confidence,
            source=source
        )

    @staticmethod
    def _merge_circles(a: List[Circle], b: List[Circle], iou_thresh: float = 0.7) -> List[Circle]:
        """Merge two circle lists, preferring higher-confidence detections."""
        merged = list(a)
        for cb in b:
            overlap = False
            for cm in merged:
                d = math.hypot(cb.x_px - cm.x_px, cb.y_px - cm.y_px)
                if d < max(cb.r_px, cm.r_px) * 1.5:
                    # Simple overlap check
                    overlap = True
                    if cb.confidence > cm.confidence:
                        merged[merged.index(cm)] = cb
                    break
            if not overlap:
                merged.append(cb)
        return merged

    # ── Ring detection ──────────────────────────────────────────────────────

    def detect_rings(self) -> "GeometryEngine":
        """Group concentric circles into rings."""
        tol = self.cfg["ring_concentric_tolerance"]
        min_count = self.cfg["ring_min_circles"]
        used = set()
        rings: List[Ring] = []
        for i, c1 in enumerate(self.circles):
            if i in used:
                continue
            group = [c1]
            for j, c2 in enumerate(self.circles):
                if i == j or j in used:
                    continue
                d = math.hypot(c1.x_px - c2.x_px, c1.y_px - c2.y_px)
                if d < tol * max(c1.r_px, c2.r_px):
                    group.append(c2)
                    used.add(j)
            if len(group) >= min_count:
                used.add(i)
                cx = float(np.mean([c.x_px for c in group]))
                cy = float(np.mean([c.y_px for c in group]))
                radii = sorted([c.r_px for c in group], reverse=True)
                res = self.cfg.get("pixel_resolution_m")
                rings.append(Ring(
                    center_x_px=cx, center_y_px=cy,
                    center_x_m=cx * res if res else None,
                    center_y_m=cy * res if res else None,
                    radii_px=radii,
                    radii_m=[r * res for r in radii] if res else [],
                    count=len(radii)
                ))
        self.rings = rings
        return self

    # ── Centroids ───────────────────────────────────────────────────────────

    def find_centroids(self) -> "GeometryEngine":
        """Compute centroids of connected components in the mask."""
        if self.mask is None:
            raise RuntimeError("Call segment() before find_centroids()")
        labels = measure.label(self.mask > 0)
        props = measure.regionprops(labels)
        res = self.cfg.get("pixel_resolution_m")
        self.centroids = []
        for p in props:
            if p.area < self.cfg["min_object_area_px"]:
                continue
            y, x = p.centroid
            self.centroids.append(Centroid(
                x_px=float(x), y_px=float(y),
                x_m=float(x) * res if res else None,
                y_m=float(y) * res if res else None,
                area_px=float(p.area),
                label=f"component_{p.label}"
            ))
        return self

    # ── Outline & bounding box ──────────────────────────────────────────────

    def extract_outline(self) -> "GeometryEngine":
        """Extract the outer contour of the entire formation."""
        if self.mask is None:
            raise RuntimeError("Call segment() before extract_outline()")
        contours, _ = cv2.findContours(self.mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            self.outline = []
            return self
        # Largest external contour
        largest = max(contours, key=cv2.contourArea)
        self.outline = [(float(pt[0][0]), float(pt[0][1])) for pt in largest]
        # Bounding box
        x, y, w, h = cv2.boundingRect(largest)
        res = self.cfg.get("pixel_resolution_m")
        self.bounding_box = {
            "x_px": x, "y_px": y, "w_px": w, "h_px": h,
            "x_m": x * res if res else None,
            "y_m": y * res if res else None,
            "w_m": w * res if res else None,
            "h_m": h * res if res else None,
        }
        return self

    # ── Symmetry estimation ───────────────────────────────────────────────────

    def estimate_symmetry(self) -> "GeometryEngine":
        """
        Estimate rotational symmetry order using angular histogram + FFT.
        Works best when centroids or circles are arranged radially.
        """
        if not self.circles and not self.centroids:
            return self
        pts = [(c.x_px, c.y_px) for c in self.circles] or [(c.x_px, c.y_px) for c in self.centroids]
        if len(pts) < 3:
            return self
        cx = float(np.mean([p[0] for p in pts]))
        cy = float(np.mean([p[1] for p in pts]))
        angles = [math.atan2(y - cy, x - cx) for x, y in pts]
        # Angular histogram
        hist, _ = np.histogram(angles, bins=360, range=(-math.pi, math.pi))
        # FFT to find dominant harmonic
        fft_vals = np.abs(rfft(hist))
        freqs = rfftfreq(len(hist), d=1.0)
        # Ignore DC, find peak
        if len(fft_vals) > 1:
            peak_idx = int(np.argmax(fft_vals[1:])) + 1
            peak_val = fft_vals[peak_idx]
            mean_val = np.mean(fft_vals[1:])
            self.symmetry_score = float(peak_val / mean_val) if mean_val > 0 else 0.0
            # symmetry order ≈ dominant frequency * 2π / bin_width, but simpler:
            # dominant harmonic index directly maps to symmetry order for 360 bins
            self.symmetry_order = int(round(peak_idx))
            if self.symmetry_order > 24:  # sanity cap
                self.symmetry_order = None
        return self

    # ── Quality assessment ───────────────────────────────────────────────────

    def assess_quality(self) -> "GeometryEngine":
        """Compute a simple confidence score based on detection richness."""
        scores = []
        # Circle detection yield
        if self.circles:
            scores.append(min(1.0, len(self.circles) / 10))
        # Ring detection
        if self.rings:
            scores.append(min(1.0, len(self.rings) / 3))
        # Centroids
        if self.centroids:
            scores.append(min(1.0, len(self.centroids) / 5))
        # Outline present
        scores.append(1.0 if len(self.outline) > 10 else 0.3)
        # Symmetry detected
        scores.append(1.0 if self.symmetry_order else 0.2)
        confidence = float(np.mean(scores)) if scores else 0.0
        self.quality = {
            "confidence": round(confidence, 3),
            "circle_count": len(self.circles),
            "ring_count": len(self.rings),
            "centroid_count": len(self.centroids),
            "outline_points": len(self.outline),
            "symmetry_order": self.symmetry_order,
            "symmetry_score": round(self.symmetry_score, 3),
        }
        return self

    # ── Result assembly ──────────────────────────────────────────────────────

    def build_result(self) -> Dict[str, Any]:
        """Assemble the final structured output."""
        res = self.cfg.get("pixel_resolution_m")
        return {
            "metadata": {
                "schema": __schema__,
                "engine_version": __version__,
                "image_file": str(self.path.name),
                "image_shape": list(self.img_bgr.shape[:2]) if self.img_bgr is not None else None,
                "timestamp": _iso_now(),
            },
            "provenance": {
                "image_file": str(self.path),
                "pixel_resolution_m": res,
                "rotation_applied_deg": self.cfg["rotation_applied_deg"],
                "threshold_method": self.cfg["threshold_method"],
                "morphology": self.cfg["morphology"],
                "denoise_strength": self.cfg["denoise_strength"],
                "circle_detection": self.cfg["circle_detection"],
                "algorithm_versions": {
                    "opencv": cv2.__version__,
                    "numpy": np.__version__,
                    "scipy": "1.x",
                    "skimage": "0.x",
                },
                "manual_edits": self.cfg["manual_edits"],
            },
            "measurements": {
                "circles": [c.to_dict() for c in self.circles],
                "centroids": [c.to_dict() for c in self.centroids],
                "rings": [r.to_dict() for r in self.rings],
                "outline": self.outline,
                "bounding_box": self.bounding_box,
            },
            "derived": {
                "symmetry": {
                    "order": self.symmetry_order,
                    "score": round(self.symmetry_score, 4),
                },
                "image_metrics": {
                    "mask_foreground_ratio": round(float((self.mask > 0).mean()), 4) if self.mask is not None else None,
                },
            },
            "quality": self.quality,
        }


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def analyze_image(image_path: str, **config) -> Dict[str, Any]:
    """
    Main entry point.  Runs the full Pass 0–1 pipeline on a single image.

    Parameters
    ----------
    image_path : str
        Path to the image file (any format OpenCV can read).
    **config : dict
        Overrides for any key in DEFAULT_CONFIG.

    Returns
    -------
    dict
        Structured result ready for JSON serialization.
    """
    engine = GeometryEngine(image_path, config)
    (
        engine
        .load()
        .segment()
        .detect_circles()
        .detect_rings()
        .find_centroids()
        .extract_outline()
        .estimate_symmetry()
        .assess_quality()
    )
    return engine.build_result()


def analyze_image_safe(image_path: str, **config) -> Dict[str, Any]:
    """
    Wrapped version that never raises — returns an error result instead.
    Useful for batch processing pipelines.
    """
    try:
        return analyze_image(image_path, **config)
    except Exception as exc:
        return {
            "metadata": {
                "schema": __schema__,
                "engine_version": __version__,
                "image_file": Path(image_path).name,
                "timestamp": _iso_now(),
                "status": "error",
            },
            "error": {
                "type": type(exc).__name__,
                "message": str(exc),
            },
            "measurements": {},
            "quality": {"confidence": 0.0},
        }


# ─────────────────────────────────────────────────────────────────────────────
# Utilities
# ─────────────────────────────────────────────────────────────────────────────

def _iso_now() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


def batch_process(image_dir: str, output_dir: str, **config) -> None:
    """
    Batch-run the geometry extractor on every image in a directory.
    Writes one JSON per image to output_dir.
    """
    import glob
    os.makedirs(output_dir, exist_ok=True)
    paths = glob.glob(os.path.join(image_dir, "*"))
    for p in paths:
        if Path(p).suffix.lower() not in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"):
            continue
        result = analyze_image_safe(p, **config)
        out_name = Path(p).stem + "_geometry.json"
        out_path = os.path.join(output_dir, out_name)
        with open(out_path, "w") as f:
            json.dump(result, f, indent=2, default=str)
        print(f"Wrote {out_path}")


# ─────────────────────────────────────────────────────────────────────────────
# CLI / Demo
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="CP8 Geometry Extractor")
    parser.add_argument("image", nargs="?", help="Path to image file")
    parser.add_argument("--resolution", "-r", type=float, default=None, help="Metres per pixel")
    parser.add_argument("--threshold", "-t", default="otsu", help="Threshold method")
    parser.add_argument("--output", "-o", default=None, help="Output JSON path")
    parser.add_argument("--batch", "-b", default=None, help="Batch-process directory")
    parser.add_argument("--batch-out", default="./geometry_output", help="Batch output dir")
    args = parser.parse_args()

    if args.batch:
        batch_process(args.batch, args.batch_out, pixel_resolution_m=args.resolution, threshold_method=args.threshold)
    elif args.image:
        result = analyze_image(
            args.image,
            pixel_resolution_m=args.resolution,
            threshold_method=args.threshold
        )
        out = json.dumps(result, indent=2, default=str)
        if args.output:
            with open(args.output, "w") as f:
                f.write(out)
            print(f"Saved to {args.output}")
        else:
            print(out)
    else:
        # Demo: create a synthetic test image and analyze it
        print("No image provided. Generating synthetic test pattern…")
        h, w = 512, 512
        synth = np.zeros((h, w), dtype=np.uint8)
        # Draw concentric circles
        cx, cy = w // 2, h // 2
        for r in [40, 70, 110, 160, 220]:
            cv2.circle(synth, (cx, cy), r, 255, 2)
        # Draw 6 radial "arms"
        for i in range(6):
            angle = i * math.pi / 3
            x2 = int(cx + 180 * math.cos(angle))
            y2 = int(cy + 180 * math.sin(angle))
            cv2.line(synth, (cx, cy), (x2, y2), 255, 2)
        test_path = "/tmp/cp8_synthetic_test.png"
        cv2.imwrite(test_path, synth)
        result = analyze_image(test_path, pixel_resolution_m=0.12, threshold_method="otsu")
        print(json.dumps(result, indent=2, default=str))
