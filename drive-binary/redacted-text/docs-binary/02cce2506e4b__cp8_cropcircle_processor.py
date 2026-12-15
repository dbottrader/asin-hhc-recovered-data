#!/usr/bin/env python3
"""
CP8 Crop Circle Geometry Extractor — Aerial Imagery Edition
============================================================
Optimized for aerial/satellite imagery of crop-circle formations.
Different segmentation strategy from petroglyph edition:
  - Region-based (flattened crops are texture/brightness differences)
  - Larger min_object_area (crop circles are big, not etched lines)
  - Lower Hough sensitivity (fewer, larger circles)
  - Perspective correction awareness

Usage:
    python cp8_cropcircle_processor.py image.jpg --resolution 0.12

Output:
    image_geometry.json  — full structured result
    image_overlay.png    — visualization with detected primitives
"""

from __future__ import annotations

import json
import math
import os
import argparse
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from scipy import ndimage
from scipy.fft import rfft, rfftfreq
from skimage import measure
from skimage.filters import threshold_otsu, threshold_multiotsu
from skimage.morphology import remove_small_objects, binary_closing

__version__ = "1.1.0"
__schema__ = "cp8.geometry.cropcircle.v1.1"

# Crop-circle optimized defaults
CC_DEFAULTS = {
    "pixel_resolution_m": None,
    "grayscale": True,
    "denoise_strength": 10,
    "threshold_method": "multiotsu",     # Better for aerial texture separation
    "morphology": ["close", "fill_holes", "remove_small"],
    "min_object_area_px": 500,           # Crop circles are large
    "circle_detection": "hough",
    "hough_dp": 1.0,
    "hough_min_dist": 50,                # Larger separation for big circles
    "hough_param1": 80,
    "hough_param2": 25,
    "hough_min_radius": 10,
    "hough_max_radius": 0,               # Auto: half min dimension
    "ring_concentric_tolerance": 0.12,
    "ring_min_circles": 2,
    "symmetry_fft_threshold": 0.35,
    "rotation_applied_deg": 0.0,
    "manual_edits": False,
    "perspective_correct": False,        # Future: correct for aerial tilt
}


@dataclass
class Circle:
    x_px: float; y_px: float; r_px: float
    x_m: Optional[float] = None
    y_m: Optional[float] = None
    r_m: Optional[float] = None
    confidence: float = 1.0
    source: str = "hough"
    def to_dict(self): return asdict(self)

@dataclass
class Ring:
    center_x_px: float; center_y_px: float
    center_x_m: Optional[float] = None
    center_y_m: Optional[float] = None
    radii_px: List[float] = None
    radii_m: List[float] = None
    count: int = 0
    def __post_init__(self):
        if self.radii_px is None: self.radii_px = []
        if self.radii_m is None: self.radii_m = []
    def to_dict(self): return asdict(self)

@dataclass
class Centroid:
    x_px: float; y_px: float
    x_m: Optional[float] = None
    y_m: Optional[float] = None
    area_px: float = 0.0
    label: str = "component"
    def to_dict(self): return asdict(self)


class CropCircleEngine:
    """Full Pass 0-1 pipeline optimized for aerial crop-circle imagery."""

    def __init__(self, image_path: str, config: Optional[Dict] = None):
        self.path = Path(image_path)
        self.cfg = {**CC_DEFAULTS, **(config or {})}
        self.img_bgr = None
        self.img_gray = None
        self.mask = None
        self.circles: List[Circle] = []
        self.rings: List[Ring] = []
        self.centroids: List[Centroid] = []
        self.outline: List[Tuple[float, float]] = []
        self.bounding_box: Dict = {}
        self.symmetry_order = None
        self.symmetry_score = 0.0
        self.quality: Dict = {}

    def load(self):
        if not self.path.exists():
            raise FileNotFoundError(f"Image not found: {self.path}")
        self.img_bgr = cv2.imread(str(self.path), cv2.IMREAD_COLOR)
        if self.img_bgr is None:
            raise ValueError(f"Could not read {self.path}")
        self.img_gray = cv2.cvtColor(self.img_bgr, cv2.COLOR_BGR2GRAY)
        if self.cfg["denoise_strength"] > 0:
            self.img_gray = cv2.fastNlMeansDenoising(
                self.img_gray, None, h=self.cfg["denoise_strength"],
                templateWindowSize=7, searchWindowSize=21)
        return self

    def segment(self):
        """Region-based segmentation for aerial crop imagery."""
        if self.img_gray is None:
            raise RuntimeError("Call load() first")
        gray = self.img_gray.astype(np.float64)
        method = self.cfg["threshold_method"].lower()

        if method == "multiotsu":
            try:
                thresholds = threshold_multiotsu(gray, classes=3)
                # Middle class = crop formation (between background and foreground)
                binary = (gray > thresholds[0]) & (gray < thresholds[1])
            except Exception:
                # Fallback to regular Otsu
                thresh = threshold_otsu(gray)
                binary = gray > thresh
        elif method == "otsu":
            thresh = threshold_otsu(gray)
            binary = gray > thresh
        else:
            raise ValueError(f"Unknown threshold: {method}")

        # Ensure formation is foreground
        if binary.mean() > 0.5:
            binary = ~binary

        # Morphology
        for op in self.cfg["morphology"]:
            if op == "close":
                binary = binary_closing(binary, footprint=np.ones((5, 5)))
            elif op == "fill_holes":
                binary = ndimage.binary_fill_holes(binary)
            elif op == "remove_small":
                binary = remove_small_objects(binary, min_size=self.cfg["min_object_area_px"])

        self.mask = binary.astype(np.uint8) * 255
        return self

    def detect_circles(self):
        if self.mask is None:
            raise RuntimeError("Call segment() first")
        mode = self.cfg["circle_detection"]
        h_circles, c_circles = [], []

        if mode in ("hough", "both"):
            h_circles = self._hough_circles()
        if mode in ("contour", "both"):
            c_circles = self._contour_circles()

        self.circles = self._merge_circles(h_circles, c_circles)
        self.circles.sort(key=lambda c: c.r_px, reverse=True)
        return self

    def _hough_circles(self):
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
        out = []
        if circles_cv is None:
            return out
        circles_cv = np.uint16(np.around(circles_cv[0]))
        for x, y, r in circles_cv:
            out.append(self._make_circle(float(x), float(y), float(r), "hough"))
        return out

    def _contour_circles(self):
        contours, _ = cv2.findContours(self.mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        out = []
        for cnt in contours:
            if len(cnt) < 5:
                continue
            area = cv2.contourArea(cnt)
            if area < self.cfg["min_object_area_px"]:
                continue
            (x, y), radius = cv2.minEnclosingCircle(cnt)
            circle_area = math.pi * radius ** 2
            confidence = min(1.0, area / circle_area) if circle_area > 0 else 0.0
            out.append(self._make_circle(x, y, radius, "contour", confidence))
        return out

    def _make_circle(self, x, y, r, source, confidence=1.0):
        res = self.cfg.get("pixel_resolution_m")
        return Circle(
            x_px=x, y_px=y, r_px=r,
            x_m=x * res if res else None,
            y_m=y * res if res else None,
            r_m=r * res if res else None,
            confidence=confidence, source=source
        )

    @staticmethod
    def _merge_circles(a, b, iou_thresh=0.7):
        merged = list(a)
        for cb in b:
            overlap = False
            for cm in merged:
                d = math.hypot(cb.x_px - cm.x_px, cb.y_px - cm.y_px)
                if d < max(cb.r_px, cm.r_px) * 1.5:
                    overlap = True
                    if cb.confidence > cm.confidence:
                        merged[merged.index(cm)] = cb
                    break
            if not overlap:
                merged.append(cb)
        return merged

    def detect_rings(self):
        tol = self.cfg["ring_concentric_tolerance"]
        min_count = self.cfg["ring_min_circles"]
        used = set()
        rings = []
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

    def find_centroids(self):
        if self.mask is None:
            raise RuntimeError("Call segment() first")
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

    def extract_outline(self):
        if self.mask is None:
            raise RuntimeError("Call segment() first")
        contours, _ = cv2.findContours(self.mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            self.outline = []
            return self
        largest = max(contours, key=cv2.contourArea)
        self.outline = [(float(pt[0][0]), float(pt[0][1])) for pt in largest]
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

    def estimate_symmetry(self):
        if not self.circles and not self.centroids:
            return self
        pts = [(c.x_px, c.y_px) for c in self.circles] or [(c.x_px, c.y_px) for c in self.centroids]
        if len(pts) < 3:
            return self
        cx = float(np.mean([p[0] for p in pts]))
        cy = float(np.mean([p[1] for p in pts]))
        angles = [math.atan2(y - cy, x - cx) for x, y in pts]
        hist, _ = np.histogram(angles, bins=360, range=(-math.pi, math.pi))
        fft_vals = np.abs(rfft(hist))
        if len(fft_vals) > 1:
            peak_idx = int(np.argmax(fft_vals[1:])) + 1
            peak_val = fft_vals[peak_idx]
            mean_val = np.mean(fft_vals[1:])
            self.symmetry_score = float(peak_val / mean_val) if mean_val > 0 else 0.0
            self.symmetry_order = int(round(peak_idx))
            if self.symmetry_order > 24:
                self.symmetry_order = None
        return self

    def assess_quality(self):
        scores = []
        if self.circles:
            scores.append(min(1.0, len(self.circles) / 10))
        if self.rings:
            scores.append(min(1.0, len(self.rings) / 3))
        if self.centroids:
            scores.append(min(1.0, len(self.centroids) / 5))
        scores.append(1.0 if len(self.outline) > 10 else 0.3)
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

    def build_result(self):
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

    def visualize(self, max_circles=50):
        """Create overlay image with detected primitives."""
        vis = self.img_bgr.copy()
        top = sorted(self.circles, key=lambda c: c.r_px, reverse=True)[:max_circles]
        for c in top:
            cv2.circle(vis, (int(c.x_px), int(c.y_px)), int(c.r_px), (0, 255, 0), 2)
            cv2.circle(vis, (int(c.x_px), int(c.y_px)), 2, (0, 0, 255), 3)
        for cent in self.centroids[:20]:
            cv2.circle(vis, (int(cent.x_px), int(cent.y_px)), 4, (255, 0, 0), -1)
        if self.outline:
            pts = np.array([[int(p[0]), int(p[1])] for p in self.outline[:300]], np.int32)
            if len(pts) > 2:
                cv2.polylines(vis, [pts], False, (0, 255, 255), 2)
        text = f"Circles: {len(self.circles)} | Rings: {len(self.rings)} | Sym: C{self.symmetry_order or '?'}"
        cv2.putText(vis, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        return vis


def _iso_now():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


def analyze_crop_circle(image_path: str, **config) -> Dict:
    """Main API: analyze a single crop-circle image."""
    engine = CropCircleEngine(image_path, config)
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


def analyze_safe(image_path: str, **config) -> Dict:
    """Never-raise wrapper for batch processing."""
    try:
        return analyze_crop_circle(image_path, **config)
    except Exception as exc:
        return {
            "metadata": {"schema": __schema__, "engine_version": __version__,
                        "image_file": Path(image_path).name, "timestamp": _iso_now(), "status": "error"},
            "error": {"type": type(exc).__name__, "message": str(exc)},
            "measurements": {}, "quality": {"confidence": 0.0},
        }


def batch_process(image_dir: str, output_dir: str, **config):
    import glob
    os.makedirs(output_dir, exist_ok=True)
    for p in glob.glob(os.path.join(image_dir, "*")):
        if Path(p).suffix.lower() not in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"):
            continue
        result = analyze_safe(p, **config)
        out_name = Path(p).stem + "_geometry.json"
        with open(os.path.join(output_dir, out_name), "w") as f:
            json.dump(result, f, indent=2, default=str)
        # Also save overlay
        if "error" not in result:
            try:
                engine = CropCircleEngine(p, config)
                engine.load().segment().detect_circles().detect_rings().find_centroids().extract_outline().estimate_symmetry().assess_quality()
                vis = engine.visualize()
                cv2.imwrite(os.path.join(output_dir, Path(p).stem + "_overlay.png"), vis)
            except Exception:
                pass
        print(f"Processed: {Path(p).name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CP8 Crop Circle Geometry Extractor")
    parser.add_argument("image", help="Path to crop-circle image")
    parser.add_argument("--resolution", "-r", type=float, default=None, help="Metres per pixel")
    parser.add_argument("--threshold", "-t", default="multiotsu", help="Threshold method")
    parser.add_argument("--output", "-o", default=None, help="Output JSON path")
    parser.add_argument("--overlay", default=None, help="Output overlay PNG path")
    parser.add_argument("--batch", "-b", default=None, help="Batch directory")
    parser.add_argument("--batch-out", default="./cc_output", help="Batch output dir")
    args = parser.parse_args()

    if args.batch:
        batch_process(args.batch, args.batch_out, pixel_resolution_m=args.resolution, threshold_method=args.threshold)
    else:
        result = analyze_crop_circle(args.image, pixel_resolution_m=args.resolution, threshold_method=args.threshold)
        out_json = json.dumps(result, indent=2, default=str)

        if args.output:
            with open(args.output, "w") as f:
                f.write(out_json)
            print(f"JSON saved: {args.output}")
        else:
            print(out_json)

        if args.overlay:
            engine = CropCircleEngine(args.image, {"pixel_resolution_m": args.resolution, "threshold_method": args.threshold})
            engine.load().segment().detect_circles().detect_rings().find_centroids().extract_outline().estimate_symmetry().assess_quality()
            vis = engine.visualize()
            cv2.imwrite(args.overlay, vis)
            print(f"Overlay saved: {args.overlay}")
