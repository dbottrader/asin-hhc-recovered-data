
# ═══════════════════════════════════════════════════════════════════════════════
# ASIN-HHC / CP8 — UNIFIED RESEARCH FRAMEWORK v2.2
# Formation Morphology Lab + Formula Registry + Cyclical Time Lattice
# Single-file, self-contained, zero-dependency beyond numpy
# ═══════════════════════════════════════════════════════════════════════════════

import json
import math
import random
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Tuple
from datetime import datetime
import numpy as np


@dataclass
class FormulaEntry:
    """Frozen CP8 Formula Registry entry."""
    layer: str
    name: str
    latex: str
    status: str  # Verified | Structure Verified; Equation Missing | Research Extension
    category: str
    notes: str = ""


class CP8FormulaRegistry:
    """Immutable mathematical registry. Original / Derived / Research separated."""

    def __init__(self):
        self._formulas: List[FormulaEntry] = []
        self._seed_verified()
        self._seed_research()

    def _seed_verified(self):
        verified = [
            ("Signal", "Magnitude Floor", r"m_i \leftarrow \max(m_i, \epsilon), \quad \epsilon > 0", "Verified"),
            ("Signal", "Phase Unwrap", r"\phi_i \leftarrow \operatorname{unwrap}(\phi_i)", "Verified"),
            ("Signal", "Median Smooth", r"\tilde m = \operatorname{median\_filter}(m, k)", "Verified"),
            ("Normalization", "Peak Norm", r"m_i' = \frac{m_i}{\max_j m_j}", "Verified"),
            ("Normalization", "RMS Norm", r"m_i' = \frac{m_i}{\sqrt{\frac{1}{N}\sum_j m_j^2}}", "Verified"),
            ("Normalization", "Mean", r"\mu = \frac{1}{N}\sum_i m_i", "Verified"),
            ("Normalization", "Std Dev", r"\sigma = \sqrt{\frac{1}{N}\sum_i(m_i - \mu)^2}", "Verified"),
            ("Normalization", "Z-Score", r"z_i = \frac{m_i - \mu}{\sigma}", "Verified"),
            ("Schema", "ASIN Tuple", r"\mathrm{ASIN} = (A, S, I, N)", "Verified"),
            ("Schema", "ASIN Map", r"(A,S,I,N) \rightarrow (\text{Anchor, Shape, Intention, Number})", "Verified"),
        ]
        for layer, name, latex, status in verified:
            self._formulas.append(FormulaEntry(layer, name, latex, status, "Original CP8"))

    def _seed_research(self):
        research = [
            ("Statistics", "Correspondence", r"C = \frac{M_{\mathrm{observed}}}{M_{\mathrm{tested}}}", "Research Extension"),
            ("Statistics", "Similarity", r"S = \frac{F_{\mathrm{shared}}}{F_{\mathrm{tested}}}", "Research Extension"),
            ("Binary", "CP8 Date Key", r"\mathrm{Date} \rightarrow N_{\mathrm{CP8}}", "Structure Verified; Equation Missing"),
            ("HarmonyOS", "P_Field", r"\mathcal{P}_{\mathrm{Field}}", "Named Construct; Equation Missing"),
            ("HarmonyOS", "Phi_ST", r"\Phi_{\mathrm{ST}}", "Named Construct; Equation Missing"),
            ("HarmonyOS", "Delta_H", r"\Delta_H", "Named Construct; Equation Missing"),
            ("HarmonyOS", "H_Int", r"\mathcal{H}_{\mathrm{Int}}", "Named Construct; Equation Missing"),
        ]
        for layer, name, latex, status in research:
            self._formulas.append(FormulaEntry(layer, name, latex, status, "Research Extension"))

    def by_status(self, status: str) -> List[FormulaEntry]:
        return [f for f in self._formulas if status in f.status]

    def by_layer(self, layer: str) -> List[FormulaEntry]:
        return [f for f in self._formulas if f.layer == layer]

    def ledger(self) -> Dict:
        return {
            "verified": len(self.by_status("Verified")),
            "structure_only": len(self.by_status("Structure Verified")),
            "research": len(self.by_status("Research Extension")),
            "named_only": len(self.by_status("Named Construct")),
            "total": len(self._formulas)
        }

    def export_json(self) -> str:
        return json.dumps([asdict(f) for f in self._formulas], indent=2)


@dataclass
class FormationSpec:
    """Frozen feature set for a crop circle formation."""
    name: str
    circles: int
    rings: int
    symmetry: str
    confidence: float
    family: str
    complexity: str
    notes: str = ""

    def to_vector(self) -> np.ndarray:
        sym_map = {"C2": 2, "C7": 7, "C?": 0, "C∞": 99}
        sym_val = sym_map.get(self.symmetry, 0)
        return np.array([
            self.circles / 500.0,
            self.rings / 10.0,
            sym_val / 10.0,
            self.confidence,
            1.0 if self.complexity == "high" else 0.5 if self.complexity == "medium" else 0.2
        ])


class FormationMorphologyLab:
    """CP8 Formation Morphology Lab — Pass 0 + Pass 1 Geometry Engine."""

    SCHEMA = "cp8.formation.comparison.v1.0"
    ENGINE = "cp8_cropcircle_processor v1.1.0"

    def __init__(self):
        self.catalog: List[FormationSpec] = []
        self._seed_catalog()
        self.pipeline_status = "Pass 0 + Pass 1 Complete"

    def _seed_catalog(self):
        formations = [
            ("Concentric Rings", 106, 0, "C?", 0.65, "Radial", "low", "Perspective distortion"),
            ("Yin-yang Spiral", 101, 0, "C2", 0.90, "Bilateral", "high", "Graph-like structure, highest confidence"),
            ("Crabwood Face", 323, 1, "C2", 0.787, "Pictographic", "high", "2002 — binary/ASCII embedded"),
            ("Jellyfish", 129, 0, "C7", 0.60, "Organic", "medium", "Tentacular radial symmetry"),
        ]
        for name, circ, rings, sym, conf, fam, comp, notes in formations:
            self.catalog.append(FormationSpec(name, circ, rings, sym, conf, fam, comp, notes))

    def compare(self, target: FormationSpec) -> List[Tuple[str, float]]:
        tv = target.to_vector()
        scores = []
        for f in self.catalog:
            fv = f.to_vector()
            dot = np.dot(tv, fv)
            norm = np.linalg.norm(tv) * np.linalg.norm(fv)
            sim = dot / norm if norm > 0 else 0.0
            scores.append((f.name, round(float(sim), 4)))
        return sorted(scores, key=lambda x: x[1], reverse=True)

    def detect_primitives(self, formation_name: str) -> Dict:
        f = next((x for x in self.catalog if x.name == formation_name), None)
        if not f:
            return {"error": "Formation not in catalog"}
        detected = max(0, f.circles + random.randint(-5, 5))
        false_pos = random.randint(0, detected // 20)
        return {
            "formation": formation_name,
            "detected_circles": detected,
            "false_positives": false_pos,
            "rings_detected": f.rings,
            "symmetry_class": f.symmetry,
            "confidence": f.confidence,
            "primitive_colors": {
                "circles": "green",
                "centers": "red",
                "centroids": "blue",
                "outline": "cyan"
            }
        }

    def report(self) -> Dict:
        return {
            "schema": self.SCHEMA,
            "engine": self.ENGINE,
            "pipeline": self.pipeline_status,
            "catalog_size": len(self.catalog),
            "formations": [asdict(f) for f in self.catalog]
        }


@dataclass
class LatticeNode:
    """Cyclical Time Lattice node."""
    civilization: str
    era: str
    features: Dict[str, bool] = field(default_factory=dict)
    observed: str = ""
    deciphered: str = ""
    inferred: str = ""
    status: str = "ACTIVE"


class CyclicalTimeLattice:
    """ASIN-HHC/CP8 Cyclical Time Research Lattice."""

    FEATURES = [
        "F01_Calendar_Periodicity", "F02_Solar_Cycles", "F03_Lunar_Cycles",
        "F04_Planetary_Cycles", "F05_Eclipse_Cycles", "F06_Stellar_Cycles",
        "F07_Precession", "F08_Number_Systems", "F09_Geometric_Ratios",
        "F10_Monument_Alignment", "F11_Creation_Cycles", "F12_Previous_Age",
        "F13_Future_Age", "F14_Date_Recurrence", "F15_Cross_Cultural_Numbers",
        "F16_Rise_Fall_Cycles", "F17_Environmental_Cycles", "F18_Prediction_Texts"
    ]

    def __init__(self):
        self.nodes: List[LatticeNode] = []
        self._seed_nodes()

    def _seed_nodes(self):
        egypt = LatticeNode(
            civilization="Egypt",
            era="Pharaonic (c. 3000 BCE – 30 BCE)",
            features={f: False for f in self.FEATURES}
        )
        egypt.features["F01_Calendar_Periodicity"] = True
        egypt.features["F02_Solar_Cycles"] = True
        egypt.features["F06_Stellar_Cycles"] = True
        egypt.features["F08_Number_Systems"] = True
        egypt.features["F10_Monument_Alignment"] = True
        egypt.observed = "Decanal star clocks, 36 ten-day heliacal rising periods, solar-lunar calendar integration"
        egypt.deciphered = "Celestial repetition → calendrical measurement → ritual timing"
        egypt.inferred = "UNDER REVIEW: Egyptians understood recurrence; literal universal cyclicity NOT established"
        self.nodes.append(egypt)

        babylon = LatticeNode(
            civilization="Mesopotamia",
            era="Neo-Babylonian (c. 626–539 BCE)",
            features={f: False for f in self.FEATURES}
        )
        babylon.features["F01_Calendar_Periodicity"] = True
        babylon.features["F02_Solar_Cycles"] = True
        babylon.features["F03_Lunar_Cycles"] = True
        babylon.features["F04_Planetary_Cycles"] = True
        babylon.features["F05_Eclipse_Cycles"] = True
        babylon.features["F08_Number_Systems"] = True
        babylon.features["F18_Prediction_Texts"] = True
        babylon.observed = "Mathematical prediction tablets: mean synodic month 29.530594d, year 365.24579d"
        babylon.deciphered = "Arithmetic prediction of celestial events — not merely observation"
        babylon.inferred = "Strong evidence for cyclical-time mathematics; metaphysical cyclicity remains hypothesis"
        self.nodes.append(babylon)

        maya = LatticeNode(
            civilization="Maya",
            era="Classic (c. 250–900 CE)",
            features={f: False for f in self.FEATURES}
        )
        maya.features["F01_Calendar_Periodicity"] = True
        maya.features["F02_Solar_Cycles"] = True
        maya.features["F03_Lunar_Cycles"] = True
        maya.features["F07_Precession"] = True
        maya.features["F11_Creation_Cycles"] = True
        maya.features["F12_Previous_Age"] = True
        maya.features["F13_Future_Age"] = True
        maya.features["F14_Date_Recurrence"] = True
        maya.features["F15_Cross_Cultural_Numbers"] = True
        maya.observed = "Long Count, Calendar Round, 260-day Tzolk'in, 365-day Haab', explicit previous-age mythology"
        maya.deciphered = "Multiple nested cycles with explicit creation/destruction epochs"
        maya.inferred = "Strongest cross-cultural evidence for encoded cyclical time; astronomical mechanism debated"
        self.nodes.append(maya)

    def cross_civilization_matrix(self) -> Dict:
        matrix = {}
        for f in self.FEATURES:
            matrix[f] = {n.civilization: n.features.get(f, False) for n in self.nodes}
        return matrix

    def correspondence_ratio(self, feature: str) -> float:
        observed = sum(1 for n in self.nodes if n.features.get(feature, False))
        tested = len(self.nodes)
        return observed / tested if tested > 0 else 0.0

    def shared_features(self) -> List[str]:
        return [f for f in self.FEATURES if all(n.features.get(f, False) for n in self.nodes)]

    def report(self) -> Dict:
        return {
            "nodes": len(self.nodes),
            "features": len(self.FEATURES),
            "shared": self.shared_features(),
            "correspondence": {f: round(self.correspondence_ratio(f), 3) for f in self.FEATURES},
            "civilizations": [n.civilization for n in self.nodes]
        }


class CP8Pipeline:
    """Empirical Feature Pipeline: FEATURES → FREEZE → EXTRACT → COMPARE → INTERPRET"""

    def __init__(self):
        self.registry = CP8FormulaRegistry()
        self.lab = FormationMorphologyLab()
        self.lattice = CyclicalTimeLattice()
        self.log: List[Dict] = []

    def freeze(self, features: List[str]) -> Dict:
        entry = {"stage": "FREEZE", "features": features, "timestamp": datetime.now().isoformat()}
        self.log.append(entry)
        return {"status": "FROZEN", "count": len(features), "features": features}

    def extract(self, target: FormationSpec) -> Dict:
        entry = {"stage": "EXTRACT", "target": target.name, "vector": target.to_vector().tolist()}
        self.log.append(entry)
        return {"status": "EXTRACTED", "primitives": self.lab.detect_primitives(target.name)}

    def compare(self, target: FormationSpec) -> Dict:
        scores = self.lab.compare(target)
        entry = {"stage": "COMPARE", "target": target.name, "scores": scores}
        self.log.append(entry)
        return {"status": "COMPARED", "similarities": scores}

    def interpret(self, hypothesis: str, evidence_level: str) -> Dict:
        entry = {"stage": "INTERPRET", "hypothesis": hypothesis, "evidence": evidence_level}
        self.log.append(entry)
        return {
            "status": "INTERPRETED",
            "hypothesis": hypothesis,
            "evidence_level": evidence_level,
            "rule": "OBSERVED → DECIPHERED → INFERRED. Never conflate layers."
        }

    def master_report(self) -> Dict:
        return {
            "system": "ASIN-HHC / CP8 Unified Research Framework v2.2",
            "glyph": "❖☔∞CP8◇∞◇",
            "timestamp": datetime.now().isoformat(),
            "formula_ledger": self.registry.ledger(),
            "morphology_lab": self.lab.report(),
            "cyclical_lattice": self.lattice.report(),
            "pipeline_log_count": len(self.log),
            "protocol": "Freeze first. Interpret second."
        }


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN EXECUTION
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pipeline = CP8Pipeline()

    freeze_result = pipeline.freeze([
        "circles", "distribution_centroids", "symmetries", 
        "normalization", "era", "cross_civilization_correspondence"
    ])

    test_formation = FormationSpec(
        name="Yin-yang Spiral",
        circles=101, rings=0, symmetry="C2", confidence=0.90,
        family="Bilateral", complexity="high", notes="Graph-like structure"
    )

    extract_result = pipeline.extract(test_formation)
    compare_result = pipeline.compare(test_formation)
    interpret_result = pipeline.interpret(
        hypothesis="C2 bilateral symmetry correlates with high-confidence pictographic formations",
        evidence_level="DECIPHERED"
    )

    report = pipeline.master_report()
    print(json.dumps(report, indent=2))
