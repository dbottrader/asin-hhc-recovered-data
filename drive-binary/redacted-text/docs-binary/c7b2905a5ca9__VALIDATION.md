# ASIN-HHC CP8 Blind Validation Protocol v0.2

## Purpose

This document defines the contract between the measurement layer (`core/`) and the interpretive layer (`interpretation/`). It specifies exactly what constitutes a passing or failing validation run, with all criteria decided **before** any test execution. No threshold may be adjusted after results are observed.

## Dataset (Frozen Artifacts)

All five input images are committed to `tests/data/` with SHA-256 checksums recorded below. No image may be added, removed, or modified after this protocol is ratified.

| ID | Filename | Description | SHA-256 (file bytes) |
|----|----------|-------------|----------------------|
| A | `arecibo_1974.png` | Canonical 1974 Arecibo message bitmap, 73×23 | `TBD — compute on commit` |
| B | `chilbolton_2001.png` | Known human-made reply, same 73×23 scaffold | `TBD — compute on commit` |
| C | `crabwood_2002.png` | Radial variant, same semantic family (CBVG-02) | `TBD — compute on commit` |
| D | `synthetic_noise_1679.png` | Random 73×23 bitmap, generated from `/dev/urandom` | `TBD — compute on commit` |
| E | `synthetic_mandala_1679.png` | Algorithmic 6-fold symmetry, no biological content | `TBD — compute on commit` |

**Ground truth labels (hidden from pipeline during test):**
- Family: A, B, C (crop-circle/reply class)
- Control: D, E (non-family)

## Preprocessing Lock

The following parameters are frozen for this validation. Any deviation constitutes a protocol violation.

```json
{
  "grayscale": "cv2.COLOR_BGR2GRAY",
  "threshold": {"method": "OTSU", "invert": true},
  "morphology": {"remove_small_objects": 3},
  "normalization": {"scale": "max(h,w)", "center": "[cy, cx]"},
  "fft": {"sample_rate": 1679, "window": "rectangular"},
  "cp8_schema": "1.0.0"
}
```

## Environment Lock

The following library versions are pinned in `requirements-validation.txt`:

```
opencv-python==4.8.1.78
numpy==1.24.3
scipy==1.11.2
scikit-image==0.21.0
networkx==3.1
pytest==7.4.0
```

Python version: `3.11.x`

## Success Criteria (All Must Pass)

### Criterion 1 — Clustering Quality
Silhouette score for the 3-family vs. 2-control split must be ≥ 0.35.

### Criterion 2 — Nearest-Neighbor Topology
In CP8 7-dimensional space, the closest pair must be A ↔ B (Arecibo ↔ Chilbolton).

### Criterion 3 — False Positive Rate
Zero control artifacts (D or E) may be assigned to the family cluster by k-means (k=2).

### Criterion 4 — Reproducibility
Ten consecutive runs on identical input must produce `metrics.npz` files that are byte-identical when timestamps are excluded.

### Criterion 5 — Mode 1 Stability
The FFT fundamental peak must remain at 3.00 ± 0.10 Hz across all family artifacts and all 10 reproducibility runs.

### Criterion 6 — Permutation Test
After 1,000 label-shuffle permutations, the observed silhouette score must exceed ≥ 950 permutation scores (p < 0.05).

### Criterion 7 — Bootstrap Stability
For each CP8 metric (C1–C7), the 95% bootstrap confidence interval (1,000 resamples) must not cross zero when comparing family mean vs. control mean.

## Failure Criteria (Any One Triggers Rejection)

| Condition | Meaning |
|-----------|---------|
| Silhouette < 0.20 | CP8 vectors do not capture scaffold similarity |
| NN closest pair ≠ A↔B | Metrics capture global structure but not local proximity |
| Mode 1 shifts > 0.15 Hz between runs | Pipeline contains non-deterministic spectral step |
| Any CP8 metric changes > 1% between runs | Floating-point or library drift detected |
| Permutation p ≥ 0.05 | Clustering is indistinguishable from chance |
| Bootstrap CI crosses zero for any C1–C7 | Metric difference is statistically unstable |

## Cross-Validation Protocol

1. **Split A**: Training = {A, B, D} | Validation = {C, E}
2. **Split B**: Training = {A, C, D} | Validation = {B, E}
3. Both splits must pass all success criteria independently.

## Outcome Interpretation

| Result | Meaning | Next Action |
|--------|---------|-------------|
| **All pass** | Measurement layer validated. CP8 vectors have predictive value for scaffold similarity. | Proceed to biological-dataset hypothesis testing. |
| **Silhouette passes, NN fails** | Global structure captured; local proximity metric needs revision. | Add graph-layer features (degree distribution, clustering coefficient) to distance metric. |
| **Reproducibility fails** | Non-deterministic step detected. | Audit OpenCV/NumPy version, fix before any interpretive work. |
| **Permutation fails** | Clustering is no better than random. | Return to `core/` — revise feature extraction. |
| **All fail** | CP8 vector is not yet a valid feature extractor. | Major revision of metrics required. |

## Hypothesis Labeling

The following mappings are **explicitly labeled as hypotheses** and may not be treated as validated measurements:

| Hypothesis | Status | Required Evidence to Advance |
|------------|--------|------------------------------|
| "Mode 1 (3.00 Hz) = Unity" | Interpretive (Level 3) | Successful prediction on ≥3 unseen datasets from independent sources |
| "Mode 5 (15.00 Hz) = Life" | Interpretive (Level 3) | Independent biological dataset showing 15 Hz peak correlated with DNA/body-plan layers |
| "CP8 vectors encode generator fingerprints" | Derived (Level 2) | Blind test on ≥5 artifacts from ≥3 distinct generators, with correct attribution |

No interpretive label may enter `core/` or be used in `analysis/` clustering without corresponding Level 1 or Level 2 evidence.

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 0.1 | 2026-08-04 | Initial protocol |
| 0.2 | 2026-08-04 | Added permutation testing, bootstrap CIs, cross-validation, explicit hypothesis labels |

## Ratification

This protocol is ratified when:
1. All five dataset SHA-256s are computed and recorded above.
2. `requirements-validation.txt` is committed with pinned versions.
3. `tests/test_blind_validation.py` passes a dry-run on the committed dataset.
