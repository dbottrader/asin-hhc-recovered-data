# ASIN-HHC CP8 Blind Validation Protocol v0.3

## Purpose

This document defines the contract between the measurement layer (`core/`) and the interpretive layer (`interpretation/`). It specifies exactly what constitutes a passing or failing validation run, with all criteria decided **before** any test execution. No threshold may be adjusted after results are observed.

## Dataset (Frozen Artifacts)

All six input images are committed to `tests/data/` with SHA-256 checksums recorded in `DATASET.md`. No image may be added, removed, or modified after this protocol is ratified. Full provenance (generation method, origin, preprocessing) is documented in `DATASET.md`.

| ID | Filename | Category | Source |
|----|----------|----------|--------|
| A | `arecibo_1974.png` | Family | External — public domain bitmap |
| B | `chilbolton_2001.png` | Family | External — documented reply formation |
| C | `crabwood_2002.png` | Family | External — documented formation photograph |
| D | `synthetic_noise_1679.png` | Control | Generated — `np.random.RandomState(seed=42)` |
| E | `synthetic_mandala_1679.png` | Control | Generated — algorithmic 6-fold symmetry |
| F | `synthetic_texture_1679.png` | Control | Generated — 3-octave Perlin-like noise |

**Ground truth labels (hidden from pipeline during test):**
- Family: A, B, C (crop-circle/reply class)
- Control: D, E, F (non-family: random, algorithmic, natural-texture)

## Preprocessing Lock

The following parameters are frozen for this validation. Any deviation constitutes a protocol violation.

```json
{
  "grayscale": "cv2.IMREAD_GRAYSCALE",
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
scikit-learn==1.3.0
networkx==3.1
pytest==7.4.0
Pillow==10.0.0
```

Python version: `3.11.x`

## Success Criteria (All Must Pass)

### Criterion 1 — Clustering Quality
Silhouette score for the 3-family vs. 3-control split must be ≥ 0.35.

### Criterion 2 — Nearest-Neighbor Topology
In CP8 7-dimensional space, the closest pair must be A ↔ B (Arecibo ↔ Chilbolton).

### Criterion 3 — False Positive Rate
Zero control artifacts (D, E, or F) may be assigned to the family cluster by k-means (k=2).

### Criterion 4 — Reproducibility
Ten consecutive runs on identical input must produce `metrics.npz` files that are byte-identical when timestamps are excluded.

### Criterion 5 — Mode 1 Stability
The FFT fundamental peak must remain at 3.00 ± 0.10 Hz across all family artifacts and all 10 reproducibility runs.

### Criterion 6 — Permutation Test
After 1,000 label-shuffle permutations, the observed silhouette score must exceed ≥ 950 permutation scores (p < 0.05).

### Criterion 7 — Bootstrap Stability
For each CP8 metric (C1–C7), the 95% bootstrap confidence interval (1,000 resamples) must not cross zero when comparing family mean vs. control mean.

### Criterion 8 — Control Separation
Each control type (random, algorithmic, natural-texture) must be farther from the family centroid than the closest family-to-family pair. This ensures the pipeline is not just separating "structured vs. unstructured" but specifically detecting the family scaffold signature.

## Failure Criteria (Any One Triggers Rejection)

| Condition | Meaning |
|-----------|---------|
| Silhouette < 0.20 | CP8 vectors do not capture scaffold similarity |
| NN closest pair ≠ A↔B | Metrics capture global structure but not local proximity |
| Mode 1 shifts > 0.15 Hz between runs | Pipeline contains non-deterministic spectral step |
| Any CP8 metric changes > 1% between runs | Floating-point or library drift detected |
| Permutation p ≥ 0.05 | Clustering is indistinguishable from chance |
| Bootstrap CI crosses zero for any C1–C7 | Metric difference is statistically unstable |
| Any control clusters with family | Pipeline cannot distinguish family scaffold from general structure |

## Cross-Validation Protocol

1. **Split A**: Training = {A, B, D} | Validation = {C, E, F}
2. **Split B**: Training = {A, C, D} | Validation = {B, E, F}
3. Both splits must pass all success criteria independently.

## Outcome Interpretation

| Result | Meaning | Next Action |
|--------|---------|-------------|
| **All pass** | Measurement layer validated. CP8 vectors have predictive value for scaffold similarity. | Proceed to biological-dataset hypothesis testing. |
| **Silhouette passes, NN fails** | Global structure captured; local proximity metric needs revision. | Add graph-layer features (degree distribution, clustering coefficient) to distance metric. |
| **Reproducibility fails** | Non-deterministic step detected. | Audit OpenCV/NumPy version, fix before any interpretive work. |
| **Permutation fails** | Clustering is no better than random. | Return to `core/` — revise feature extraction. |
| **Control separation fails** | Metrics detect "structure" generally, not family scaffold specifically. | Add negative-control-specific features or revise C1–C7 weighting. |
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
| 0.1 | 2026-08-04 | Initial 5-artifact protocol |
| 0.2 | 2026-08-04 | Added permutation testing, bootstrap CIs, cross-validation, explicit hypothesis labels |
| 0.3 | 2026-08-04 | Added natural texture control (F), fixed-seed PRNG for D, algorithmic spec for E, control separation criterion, DATASET.md provenance chain |

## Ratification

This protocol is ratified when:
1. All six dataset SHA-256s are computed and recorded in `DATASET.md`.
2. `requirements-validation.txt` is committed with pinned versions.
3. `scripts/generate_validation_artifacts.py` produces identical outputs on every run.
4. `tests/test_blind_validation.py` passes a dry-run on the committed dataset.
5. `DATASET.md` and `VALIDATION.md` are cross-referenced and committed.
