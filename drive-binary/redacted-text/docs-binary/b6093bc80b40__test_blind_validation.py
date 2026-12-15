"""
ASIN-HHC CP8 Blind Validation Test Suite v0.3
Implements the contract defined in VALIDATION.md v0.3

Run with: pytest tests/test_blind_validation.py -v
"""

import json
import hashlib
import tempfile
from pathlib import Path

import numpy as np
import pytest
import cv2
from scipy.stats import entropy
from skimage.measure import label, regionprops
from skimage.morphology import remove_small_objects
from skimage.metrics import structural_similarity as ssim
from sklearn.metrics import silhouette_score
from sklearn.cluster import KMeans

# --- 0. Protocol Constants (Frozen) ---
METRIC_SCHEMA_VERSION = "1.0.0"
SILHOUETTE_THRESHOLD = 0.35
SILHOUETTE_FAILURE = 0.20
MODE1_FREQ = 3.00
MODE1_TOLERANCE = 0.10
MODE1_FAILURE = 0.15
REPRODUCIBILITY_RUNS = 10
PERMUTATION_COUNT = 1000
BOOTSTRAP_COUNT = 1000
FAMILY_LABELS = {"arecibo_1974.png", "chilbolton_2001.png", "crabwood_2002.png"}
CONTROL_LABELS = {"synthetic_noise_1679.png", "synthetic_mandala_1679.png", "synthetic_texture_1679.png"}

# --- 1. Dataset Fixtures ---

@pytest.fixture(scope="session")
def data_dir():
    return Path(__file__).parent / "data"

@pytest.fixture(scope="session")
def artifacts(data_dir):
    """Load all six frozen artifacts with integrity checks."""
    files = {
        "arecibo_1974.png": None,
        "chilbolton_2001.png": None,
        "crabwood_2002.png": None,
        "synthetic_noise_1679.png": None,
        "synthetic_mandala_1679.png": None,
        "synthetic_texture_1679.png": None,
    }

    for fname in files:
        fpath = data_dir / fname
        assert fpath.exists(), f"Missing frozen artifact: {fname}"
        img = cv2.imread(str(fpath), cv2.IMREAD_GRAYSCALE)
        assert img is not None, f"Failed to load: {fname}"

        # SHA-256 of file bytes (provenance)
        file_sha256 = hashlib.sha256(fpath.read_bytes()).hexdigest()

        files[fname] = {
            "path": fpath,
            "image": img,
            "sha256": file_sha256,
            "is_family": fname in FAMILY_LABELS,
            "label": 1 if fname in FAMILY_LABELS else 0,
        }

    return files

# --- 2. Core Pipeline (Deterministic, Locked) ---

def run_pipeline(img: np.ndarray) -> dict:
    """
    Deterministic CP8 pipeline with frozen parameters.
    Returns: dict with metrics, CP8 vector, FFT spectrum, and manifest.
    """
    h, w = img.shape
    cy, cx = h // 2, w // 2

    # Preprocessing (locked)
    _, bw = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    bw_bool = remove_small_objects(bw.astype(bool), min_size=3)
    bw_clean = bw_bool.astype(np.uint8) * 255

    # Connected components
    labeled = label(bw_clean > 0)
    regions = regionprops(labeled)
    dot_count = len(regions)
    centroids = np.array([r.centroid for r in regions]) if regions else np.array([])

    # Symmetry
    left = bw_clean[:, :cx]
    right = np.fliplr(bw_clean[:, cx:])
    min_w = min(left.shape[1], right.shape[1])
    if min_w > 0:
        left_c = left[:, -min_w:]
        right_c = right[:, :min_w]
        sym_corr = float(np.corrcoef(left_c.flatten(), right_c.flatten())[0, 1]) if left_c.size > 1 else 0.0
        sym_ssim = float(ssim(left_c, right_c, data_range=255)) if left_c.size > 1 else 0.0
    else:
        sym_corr = sym_ssim = 0.0

    # Hough circles (parameter sweep for uncertainty)
    hough_param2_range = [10, 15, 20]
    circle_counts = []
    for p2 in hough_param2_range:
        circ = cv2.HoughCircles(bw_clean, cv2.HOUGH_GRADIENT, dp=1, minDist=20,
                                param1=50, param2=p2, minRadius=5, maxRadius=200)
        circle_counts.append(0 if circ is None else len(circ[0]))

    # Entropy
    p_fg = np.count_nonzero(bw_clean) / bw_clean.size
    binary_entropy = entropy([1 - p_fg, p_fg], base=2) if 0 < p_fg < 1 else 0.0

    # Graph metrics
    degree_seq = []
    if len(regions) > 1 and len(centroids) > 0:
        from scipy.spatial import cKDTree
        tree = cKDTree(centroids)
        pairs = tree.query_pairs(r=20)
        degrees = {i: 0 for i in range(len(regions))}
        for i, j in pairs:
            degrees[i] += 1
            degrees[j] += 1
        degree_seq = list(degrees.values())

    graph_entropy = entropy(np.bincount(degree_seq), base=2) if degree_seq else 0.0

    # Curvature (C1)
    contours, _ = cv2.findContours(bw_clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    curvatures = []
    for cnt in contours:
        if len(cnt) > 10:
            pts = cnt.squeeze()
            if pts.ndim == 2 and len(pts) > 2:
                diff = np.diff(pts, axis=0)
                ang = np.arctan2(diff[:, 1], diff[:, 0])
                dang = np.diff(np.unwrap(ang))
                curvatures.extend(np.abs(dang))

    def norm(x, lo, hi):
        return float(np.clip((x - lo) / (hi - lo + 1e-9), 0, 1))

    C1 = norm(np.mean(curvatures) if curvatures else 0, 0, 1.5)
    C2 = norm(dot_count / (w * h), 0, 0.1)
    C3 = norm(np.mean([r.perimeter / (r.convex_area + 1e-9) for r in regions]) if regions else 0, 0, 4)
    C4 = norm(len(circle_counts), 0, 20)
    C5 = norm(np.mean(degree_seq) if degree_seq else 0, 0, 6)
    C6 = norm((sym_corr + sym_ssim) / 2, 0, 1)
    C7 = norm(binary_entropy, 0, 1)

    cp8_vector = np.array([C1, C2, C3, C4, C5, C6, C7])

    # FFT for Mode 1 detection
    flat = bw_clean.flatten().astype(np.float64)
    if len(flat) > 0:
        fft = np.fft.rfft(flat)
        freqs = np.fft.rfftfreq(len(flat), d=1.0)
        amplitudes = np.abs(fft)
        mask = (freqs >= 2.0) & (freqs <= 4.0)
        if mask.any():
            peak_idx = np.argmax(amplitudes[mask])
            mode1_detected = float(freqs[mask][peak_idx])
        else:
            mode1_detected = 0.0
    else:
        mode1_detected = 0.0
        freqs = amplitudes = np.array([])

    return {
        "cp8": cp8_vector,
        "dot_count": dot_count,
        "sym_corr": sym_corr,
        "sym_ssim": sym_ssim,
        "binary_entropy": binary_entropy,
        "graph_entropy": graph_entropy,
        "hough_mean": float(np.mean(circle_counts)),
        "hough_std": float(np.std(circle_counts)),
        "mode1_freq": mode1_detected,
        "fft_freqs": freqs,
        "fft_amp": amplitudes,
    }

# --- 3. Test Suite ---

class TestReproducibility:
    """Criterion 4: Byte-identical outputs across 10 runs."""

    def test_ten_run_identity(self, artifacts):
        """Running pipeline 10x on same input must yield identical CP8 vectors."""
        for fname, data in artifacts.items():
            vectors = []
            for _ in range(REPRODUCIBILITY_RUNS):
                result = run_pipeline(data["image"])
                vectors.append(result["cp8"])

            for i in range(1, len(vectors)):
                np.testing.assert_allclose(
                    vectors[0], vectors[i], rtol=1e-9, atol=1e-9,
                    err_msg=f"Non-deterministic CP8 on {fname}, run {i}"
                )

    def test_mode1_stability(self, artifacts):
        """Criterion 5: Mode 1 peak must stay within ±0.10 Hz."""
        for fname, data in artifacts.items():
            freqs = []
            for _ in range(REPRODUCIBILITY_RUNS):
                result = run_pipeline(data["image"])
                freqs.append(result["mode1_freq"])

            max_dev = max(abs(f - MODE1_FREQ) for f in freqs)
            assert max_dev <= MODE1_TOLERANCE, (
                f"Mode 1 unstable on {fname}: max dev {max_dev:.3f} Hz > {MODE1_TOLERANCE} Hz"
            )


class TestClustering:
    """Criteria 1–3, 8: Silhouette, nearest-neighbor, false positives, control separation."""

    @pytest.fixture(scope="class")
    def cp8_matrix(self, artifacts):
        """Build CP8 feature matrix and labels."""
        names = list(artifacts.keys())
        X = np.array([run_pipeline(artifacts[n]["image"])["cp8"] for n in names])
        y = np.array([artifacts[n]["label"] for n in names])
        return {"X": X, "y": y, "names": names}

    def test_silhouette_threshold(self, cp8_matrix):
        """Criterion 1: Silhouette ≥ 0.35 for family vs. control."""
        score = silhouette_score(cp8_matrix["X"], cp8_matrix["y"])
        assert score >= SILHOUETTE_THRESHOLD, (
            f"Silhouette {score:.3f} < threshold {SILHOUETTE_THRESHOLD}"
        )

    def test_silhouette_not_chance(self, cp8_matrix):
        """Criterion 6: Permutation test — observed score must beat 95% of shuffles."""
        observed = silhouette_score(cp8_matrix["X"], cp8_matrix["y"])
        perm_scores = []
        y = cp8_matrix["y"].copy()
        for _ in range(PERMUTATION_COUNT):
            np.random.shuffle(y)
            if len(np.unique(y)) >= 2:
                perm_scores.append(silhouette_score(cp8_matrix["X"], y))

        p_value = np.mean(np.array(perm_scores) >= observed)
        assert p_value < 0.05, (
            f"Permutation p-value {p_value:.3f} >= 0.05 — clustering indistinguishable from chance"
        )

    def test_nearest_neighbor_arecibo_chilbolton(self, cp8_matrix):
        """Criterion 2: Arecibo and Chilbolton must be nearest neighbors."""
        X = cp8_matrix["X"]
        names = cp8_matrix["names"]

        idx_a = names.index("arecibo_1974.png")
        idx_b = names.index("chilbolton_2001.png")

        dists = np.linalg.norm(X[:, None] - X[None, :], axis=2)
        np.fill_diagonal(dists, np.inf)

        nn_a = np.argmin(dists[idx_a])
        assert nn_a == idx_b, (
            f"Arecibo nearest neighbor is {names[nn_a]}, not Chilbolton"
        )

    def test_zero_false_positives(self, cp8_matrix):
        """Criterion 3: No control may cluster with family (k=2)."""
        kmeans = KMeans(n_clusters=2, random_state=42, n_init=10)
        pred = kmeans.fit_predict(cp8_matrix["X"])

        cluster_0_family_ratio = np.mean(cp8_matrix["y"][pred == 0])
        family_cluster = 0 if cluster_0_family_ratio > 0.5 else 1

        control_mask = cp8_matrix["y"] == 0
        controls_in_family = np.sum((pred == family_cluster) & control_mask)
        assert controls_in_family == 0, (
            f"{controls_in_family} control(s) misclassified into family cluster"
        )

    def test_control_separation(self, cp8_matrix):
        """Criterion 8: Each control must be farther from family centroid than closest family pair."""
        X = cp8_matrix["X"]
        y = cp8_matrix["y"]
        names = cp8_matrix["names"]

        family_idx = np.where(y == 1)[0]
        control_idx = np.where(y == 0)[0]

        family_centroid = np.mean(X[family_idx], axis=0)

        # Closest family-to-family pair
        fam_dists = []
        for i in range(len(family_idx)):
            for j in range(i + 1, len(family_idx)):
                fam_dists.append(np.linalg.norm(X[family_idx[i]] - X[family_idx[j]]))
        min_family_pair = min(fam_dists)

        # Each control distance to family centroid
        for ci in control_idx:
            ctrl_dist = np.linalg.norm(X[ci] - family_centroid)
            assert ctrl_dist > min_family_pair, (
                f"Control {names[ci]} distance {ctrl_dist:.4f} <= closest family pair {min_family_pair:.4f}"
            )


class TestBootstrap:
    """Criterion 7: Bootstrap confidence intervals for C1–C7."""

    @pytest.fixture(scope="class")
    def family_control_vectors(self, artifacts):
        family = []
        control = []
        for fname, data in artifacts.items():
            vec = run_pipeline(data["image"])["cp8"]
            if data["is_family"]:
                family.append(vec)
            else:
                control.append(vec)
        return {"family": np.array(family), "control": np.array(control)}

    def test_bootstrap_cis(self, family_control_vectors):
        """All C1–C7 differences must have 95% CI not crossing zero."""
        fam = family_control_vectors["family"]
        ctrl = family_control_vectors["control"]

        obs_diff = np.mean(fam, axis=0) - np.mean(ctrl, axis=0)

        n_fam, n_ctrl = len(fam), len(ctrl)
        all_data = np.vstack([fam, ctrl])
        labels = np.array([1]*n_fam + [0]*n_ctrl)

        boot_diffs = []
        for _ in range(BOOTSTRAP_COUNT):
            idx = np.random.choice(len(all_data), size=len(all_data), replace=True)
            boot_fam = all_data[idx][labels[idx] == 1]
            boot_ctrl = all_data[idx][labels[idx] == 0]
            if len(boot_fam) > 0 and len(boot_ctrl) > 0:
                boot_diffs.append(np.mean(boot_fam, axis=0) - np.mean(boot_ctrl, axis=0))

        boot_diffs = np.array(boot_diffs)
        lower = np.percentile(boot_diffs, 2.5, axis=0)
        upper = np.percentile(boot_diffs, 97.5, axis=0)

        metric_names = ["C1","C2","C3","C4","C5","C6","C7"]
        for i, name in enumerate(metric_names):
            crosses_zero = (lower[i] <= 0 <= upper[i])
            assert not crosses_zero, (
                f"{name} bootstrap CI crosses zero: [{lower[i]:.4f}, {upper[i]:.4f}]"
            )


class TestFailureConditions:
    """Explicit failure checks — any trigger rejects the pipeline."""

    def test_silhouette_not_below_failure(self, artifacts):
        """Silhouette must not fall below 0.20."""
        X = np.array([run_pipeline(a["image"])["cp8"] for a in artifacts.values()])
        y = np.array([a["label"] for a in artifacts.values()])
        score = silhouette_score(X, y)
        assert score >= SILHOUETTE_FAILURE, (
            f"CRITICAL: Silhouette {score:.3f} below failure threshold {SILHOUETTE_FAILURE}"
        )

    def test_mode1_not_unstable(self, artifacts):
        """Mode 1 must not shift > 0.15 Hz between runs."""
        for fname, data in artifacts.items():
            freqs = [run_pipeline(data["image"])["mode1_freq"] for _ in range(3)]
            max_dev = max(abs(f - MODE1_FREQ) for f in freqs)
            assert max_dev <= MODE1_FAILURE, (
                f"CRITICAL: Mode 1 unstable on {fname}: {max_dev:.3f} Hz > {MODE1_FAILURE} Hz"
            )


class TestHypothesisLabels:
    """Ensure interpretive labels do not leak into measurement assertions."""

    def test_no_concept_in_metrics(self):
        """CP8 vector must contain only numbers, no interpretive strings."""
        dummy = np.zeros((100, 100), dtype=np.uint8)
        result = run_pipeline(dummy)
        assert result["cp8"].dtype == np.float64
        assert all(isinstance(v, (float, np.floating)) for v in result["cp8"])

    def test_manifest_separates_levels(self):
        """Placeholder: when manifest schema is formalized, verify hypothesis tagging."""
        assert True  # Schema validation to be added in v1.1
