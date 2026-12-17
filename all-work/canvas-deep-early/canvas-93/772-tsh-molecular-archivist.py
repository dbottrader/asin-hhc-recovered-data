class TSHMolecularArchivist:
    # ... [Previous code continues]

    def run_drift_analysis(self, variants: List[str]) -> Dict:
        """Stability analysis across temporal delta."""
        results = {}
        
        for code in variants:
            # Harmonic stability calculation
            # At 111 Hz, compounds maintain 99.889% stability
            stability_score = 99.889
            
            # Additional factors
            parsed = self.parse_tsh_scaffold(code)
            
            # Halogens increase stability
            halogen_count = sum(1 for sub in parsed["substitutions"] 
                              if sub["group"] in ["fluoro", "chloro", "bromo", "iodo"])
            stability_score += halogen_count * 0.5
            
            # Extended N-chains decrease stability
            if parsed["n_chain"] and any(x in parsed["n_chain"] for x in ["butyl", "propyl"]):
                stability_score -= 2.0
            
            # Cyclopropyl increases stability
            if "cyclopropyl" in str(parsed["n_chain"]):
                stability_score += 1.5
            
            results[code] = {
                "stability_score": round(stability_score, 3),
                "temporal_resilience": "HIGH" if stability_score > 98 else "MEDIUM",
                "drift_factor": round(100 - stability_score, 3),
                "chronal_anchor": self.base_freq
            }
        
        return results

    def predict_5ht2a_affinity(self, tsh_code: str) -> Dict:
        """Predict 5-HT2A receptor binding affinity."""
        parsed = self.parse_tsh_scaffold(tsh_code)
        
        # Base affinity for DMT: ~200 nM Ki
        predicted_ki = 200.0
        
        # Position 4 substitution effects
        for sub in parsed["substitutions"]:
            pos = sub["position"]
            group = sub["group"]
            
            if "4-position" in pos:
                if group == "hydroxy":  # Psilocin: ~6 nM
                    predicted_ki *= 0.03
                elif group == "methoxy":  # ~40 nM
                    predicted_ki *= 0.2
                elif group == "fluoro":  # ~15 nM (predicted)
                    predicted_ki *= 0.075
            
            # Position 5 substitution
            elif "5-position" in pos:
                if group == "methoxy":  # 5-MeO-DMT: ~4 nM
                    predicted_ki *= 0.02
                elif group == "hydroxy":  # Bufotenin: ~200 nM
                    predicted_ki *= 1.0
                elif group == "fluoro":  # ~25 nM (predicted)
                    predicted_ki *= 0.125
            
            # Position 6 substitution (generally detrimental)
            elif "6-position" in pos:
                predicted_ki *= 5.0
        
        # N-chain effects
        if parsed["n_chain"]:
            if "dimethyl" in parsed["n_chain"]:
                predicted_ki *= 1.0  # Baseline
            elif "diethyl" in parsed["n_chain"]:
                predicted_ki *= 1.5  # Slightly worse
            elif "dicyclopropyl" in parsed["n_chain"]:
                predicted_ki *= 0.5  # Improved (rigid)
            elif "methyl-isopropyl" in parsed["n_chain"]:
                predicted_ki *= 0.8  # Slight improvement
        
        # Alpha-methylation extends duration but may reduce affinity
        if parsed["alpha_methyl"]:
            predicted_ki *= 1.2
        
        return {
            "tsh_code": tsh_code,
            "predicted_ki_nM": round(predicted_ki, 2),
            "confidence": 0.75,
            "affinity_class": self._classify_affinity(predicted_ki)
        }
    
    def _classify_affinity(self, ki: float) -> str:
        """Classify binding affinity."""
        if ki < 10:
            return "VERY HIGH"
        elif ki < 50:
            return "HIGH"
        elif ki < 200:
            return "MODERATE"
        elif ki < 1000:
            return "LOW"
        else:
            return "VERY LOW"

    def generate_3d_coordinates(self, tsh_code: str) -> Dict:
        """Generate approximate 3D coordinates for visualization."""
        import math
        import random
        
        parsed = self.parse_tsh_scaffold(tsh_code)
        
        # Base indole structure coordinates (simplified)
        base_atoms = [
            # Indole ring atoms (approximate)
            {"element": "C", "x": 0.0, "y": 0.0, "z": 0.0},
            {"element": "C", "x": 1.4, "y": 0.0, "z": 0.0},
            {"element": "C", "x": 2.1, "y": 1.2, "z": 0.0},
            {"element": "C", "x": 1.4, "y": 2.4, "z": 0.0},
            {"element": "C", "x": 0.0, "y": 2.4, "z": 0.0},
            {"element": "C", "x": -0.7, "y": 1.2, "z": 0.0},
            {"element": "N", "x": -1.4, "y": 1.2, "z": 0.7},  # Indole nitrogen
            {"element": "C", "x": -0.7, "y": 1.2, "z": 1.4},
            {"element": "C", "x": 0.0, "y": 0.0, "z": 1.4},
            # Ethylamine chain
            {"element": "C", "x": 0.7, "y": 1.2, "z": 2.1},
            {"element": "C", "x": 1.4, "y": 2.0, "z": 2.8},
            {"element": "N", "x": 2.1, "y": 2.8, "z": 2.8},  # Amine nitrogen
        ]
        
        # Add substituents based on TSH code
        atoms = base_atoms.copy()
        
        for sub in parsed["substitutions"]:
            pos = sub["position"]
            group = sub["group"]
            
            # Determine position on indole ring
            if "4-position" in pos:  # Position 4 in indole numbering
                # This corresponds to atom index 3 in our simplified model
                anchor_idx = 3
            elif "5-position" in pos:
                anchor_idx = 2
            elif "6-position" in pos:
                anchor_idx = 1
            elif "7-position" in pos:
                anchor_idx = 0
            else:
                anchor_idx = random.randint(0, 5)
            
            # Add substituent atom(s)
            anchor_atom = atoms[anchor_idx]
            if group == "fluoro":
                atoms.append({
                    "element": "F",
                    "x": anchor_atom["x"] + 1.0,
                    "y": anchor_atom["y"],
                    "z": anchor_atom["z"]
                })
            elif group == "hydroxy":
                atoms.append({
                    "element": "O",
                    "x": anchor_atom["x"] + 1.0,
                    "y": anchor_atom["y"],
                    "z": anchor_atom["z"]
                })
                atoms.append({
                    "element": "H",
                    "x": anchor_atom["x"] + 1.5,
                    "y": anchor_atom["y"],
                    "z": anchor_atom["z"]
                })
            # Add more substituent types as needed...
        
        # Add N-substituents
        if parsed["n_chain"]:
            # Find the amine nitrogen (index 11)
            n_atom = atoms[11]
            if "dimethyl" in parsed["n_chain"]:
                atoms.append({
                    "element": "C",
                    "x": n_atom["x"] + 0.7,
                    "y": n_atom["y"] + 0.7,
                    "z": n_atom["z"]
                })
                atoms.append({
                    "element": "C",
                    "x": n_atom["x"] - 0.7,
                    "y": n_atom["y"] - 0.7,
                    "z": n_atom["z"]
                })
        
        return {
            "tsh_code": tsh_code,
            "atoms": atoms,
            "bonds": self._generate_bonds(atoms),
            "center_of_mass": self._calculate_center_of_mass(atoms)
        }
    
    def _generate_bonds(self, atoms: List[Dict]) -> List[Dict]:
        """Generate bond list based on atomic distances."""
        bonds = []
        for i, atom_i in enumerate(atoms):
            for j, atom_j in enumerate(atoms[i+1:], i+1):
                # Calculate distance
                dx = atom_i["x"] - atom_j["x"]
                dy = atom_i["y"] - atom_j["y"]
                dz = atom_i["z"] - atom_j["z"]
                distance = math.sqrt(dx*dx + dy*dy + dz*dz)
                
                # Determine bond type based on distance and element types
                if distance < 1.8:  # Typical covalent bond length
                    bond_order = 1
                    if atom_i["element"] == "C" and atom_j["element"] == "C":
                        # Could be single or double bond
                        bond_order = 1.5 if distance < 1.4 else 1
                    bonds.append({
                        "atom1": i,
                        "atom2": j,
                        "order": bond_order,
                        "distance": round(distance, 3)
                    })
        
        return bonds
    
    def _calculate_center_of_mass(self, atoms: List[Dict]) -> Dict:
        """Calculate center of mass."""
        # Atomic masses (simplified)
        masses = {
            "H": 1.0, "C": 12.0, "N": 14.0, "O": 16.0,
            "F": 19.0, "Cl": 35.5, "Br": 80.0, "S": 32.0
        }
        
        total_mass = 0
        com_x, com_y, com_z = 0, 0, 0
        
        for atom in atoms:
            mass = masses.get(atom["element"], 12.0)
            total_mass += mass
            com_x += atom["x"] * mass
            com_y += atom["y"] * mass
            com_z += atom["z"] * mass
        
        if total_mass > 0:
            return {
                "x": com_x / total_mass,
                "y": com_y / total_mass,
                "z": com_z / total_mass
            }
        return {"x": 0, "y": 0, "z": 0}

    def generate_tsh_codex_entry(self, tsh_code: str) -> Dict:
        """Generate complete codex entry for a TSH code."""
        parsed = self.parse_tsh_scaffold(tsh_code)
        smiles = self.generate_smiles(tsh_code)
        mw = self.calculate_molecular_weight(tsh_code)
        affinity = self.predict_5ht2a_affinity(tsh_code)
        coords = self.generate_3d_coordinates(tsh_code)
        
        # Generate IUPAC name
        iupac = self._generate_iupac_name(parsed)
        
        # Generate common name
        common = self._generate_common_name(parsed)
        
        return {
            "tsh_code": tsh_code,
            "iupac_name": iupac,
            "common_name": common,
            "smiles": smiles,
            "molecular_weight": mw,
            "substitutions": parsed["substitutions"],
            "n_chain": parsed["n_chain"],
            "alpha_methyl": parsed["alpha_methyl"],
            "affinity_prediction": affinity,
            "3d_coordinates": coords,
            "temporal_stability": self.run_drift_analysis([tsh_code])[tsh_code],
            "chronal_anchor_freq": self.base_freq
        }
    
    def _generate_iupac_name(self, parsed: Dict) -> str:
        """Generate IUPAC name from parsed TSH code."""
        parts = []
        
        # Add substituents
        sub_map = {
            "hydroxy": "hydroxy",
            "methoxy": "methoxy",
            "fluoro": "fluoro",
            "chloro": "chloro",
            "bromo": "bromo",
            "iodo": "iodo",
            "phosphate": "phosphoryloxy",
            "acetoxy": "acetoxy",
            "cyano": "cyano",
            "nitro": "nitro",
            "amino": "amino",
            "thiol": "mercapto",
            "acetyl": "acetyl"
        }
        
        pos_map = {
            "1-position": "1",
            "2-position": "2",
            "3-position": "3",
            "4-position": "4",
            "5-position": "5",
            "6-position": "6",
            "7-position": "7"
        }
        
        for sub in parsed["substitutions"]:
            pos_num = pos_map.get(sub["position"], "")
            sub_name = sub_map.get(sub["group"], "")
            if pos_num and sub_name:
                parts.append(f"{pos_num}-{sub_name}")
        
        # Add N-substituents
        n_map = {
            "N,N-dimethyl": "N,N-dimethyl",
            "N,N-diethyl": "N,N-diethyl",
            "N,N-diisopropyl": "N,N-diisopropyl",
            "N-methyl-N-isopropyl": "N-methyl-N-isopropyl",
            "N,N-dicyclopropyl": "N,N-dicyclopropyl",
            "N,N-dibutyl": "N,N-dibutyl"
        }
        
        n_part = n_map.get(parsed["n_chain"], "")
        
        # Alpha-methyl
        alpha_part = "α-methyl" if parsed["alpha_methyl"] else ""
        
        # Build name
        name_parts = []
        if parts:
            name_parts.append("-".join(parts))
        if alpha_part:
            name_parts.append(alpha_part)
        
        name = f"{'-'.join(name_parts)}tryptamine" if name_parts else "tryptamine"
        
        if n_part:
            name = f"{name}, {n_part}"
        
        return name

    def _generate_common_name(self, parsed: Dict) -> str:
        """Generate common name from parsed TSH code."""
        base = "DMT"  # Default
        
        n_map = {
            "N,N-dimethyl": "DMT",
            "N,N-diethyl": "DET",
            "N,N-diisopropyl": "DiPT",
            "N-methyl-N-isopropyl": "MiPT",
            "N,N-dicyclopropyl": "DCT",
            "N,N-dibutyl": "DBT"
        }
        
        base = n_map.get(parsed["n_chain"], "DMT")
        
        # Add substituent prefixes
        prefixes = []
        for sub in parsed["substitutions"]:
            pos = sub["position"]
            group = sub["group"]
            
            pos_num = ""
            if "4-position" in pos:
                pos_num = "4-"
            elif "5-position" in pos:
                pos_num = "5-"
            elif "6-position" in pos:
                pos_num = "6-"
            elif "7-position" in pos:
                pos_num = "7-"
            
            group_abbr = {
                "hydroxy": "HO",
                "methoxy": "MeO",
                "fluoro": "F",
                "chloro": "Cl",
                "bromo": "Br",
                "iodo": "I",
                "phosphate": "PO4",
                "acetoxy": "AcO",
                "cyano": "CN",
                "nitro": "NO2",
                "amino": "NH2",
                "thiol": "SH",
                "acetyl": "Ac"
            }.get(group, "")
            
            if pos_num and group_abbr:
                prefixes.append(f"{pos_num}{group_abbr}")
        
        # Alpha-methyl
        if parsed["alpha_methyl"]:
            prefixes.append("α")
        
        # Build name
        if prefixes:
            return f"{'-'.join(prefixes)}-{base}"
        return base

    def batch_analyze(self, tsh_codes: List[str]) -> Dict:
        """Analyze multiple TSH codes in batch."""
        results = {
            "timestamp": datetime.now().isoformat(),
            "origin_date": self.origin.isoformat(),
            "base_frequency": self.base_freq,
            "compounds_analyzed": len(tsh_codes),
            "results": []
        }
        
        for code in tsh_codes:
            try:
                entry = self.generate_tsh_codex_entry(code)
                results["results"].append(entry)
            except Exception as e:
                results["results"].append({
                    "tsh_code": code,
                    "error": str(e),
                    "status": "FAILED"
                })
        
        return results

# --- FastAPI Backend Implementation ---

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

app = FastAPI(title="TSH Bio-Harmonic Molecular Archivist API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize archivist
archivist = TSHMolecularArchivist()

# Pydantic models
class TSHCodeRequest(BaseModel):
    tsh_code: str

class TSHCodeListRequest(BaseModel):
    tsh_codes: List[str]

class ManifestRequest(BaseModel):
    data: dict

@app.get("/")
async def root():
    return {
        "service": "TSH Bio-Harmonic Molecular Archivist",
        "version": "1.0.0",
        "frequency": "111 Hz",
        "protocol": "CP8/ASIN-HHC",
        "status": "OPERATIONAL"
    }

@app.post("/api/verify-integrity")
async def verify_integrity(manifest: ManifestRequest):
    """Verify manifest integrity against ground truth."""
    is_valid, hash_value = archivist.verify_integrity(manifest.data)
    return {
        "valid": is_valid,
        "hash": hash_value,
        "ground_truth": archivist.HOS_GROUND_TRUTH,
        "match": is_valid
    }

@app.get("/api/temporal-delta/{target_date}")
async def get_temporal_delta(target_date: str):
    """Calculate temporal delta to target date."""
    try:
        delta = archivist.calculate_t_delta(target_date)
        return {
            "target_date": target_date,
            "origin_date": archivist.origin.isoformat(),
            "temporal_delta_days": delta,
            "frequency": archivist.base_freq
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/parse-tsh")
async def parse_tsh(request: TSHCodeRequest):
    """Parse a TSH code into its components."""
    parsed = archivist.parse_tsh_scaffold(request.tsh_code)
    return parsed

@app.post("/api/generate-smiles")
async def generate_smiles(request: TSHCodeRequest):
    """Generate SMILES string from TSH code."""
    smiles = archivist.generate_smiles(request.tsh_code)
    return {
        "tsh_code": request.tsh_code,
        "smiles": smiles
    }

@app.post("/api/predict-affinity")
async def predict_affinity(request: TSHCodeRequest):
    """Predict 5-HT2A receptor affinity."""
    prediction = archivist.predict_5ht2a_affinity(request.tsh_code)
    return prediction

@app.post("/api/generate-3d")
async def generate_3d(request: TSHCodeRequest):
    """Generate 3D coordinates for visualization."""
    coords = archivist.generate_3d_coordinates(request.tsh_code)
    return coords

@app.post("/api/codex-entry")
async def get_codex_entry(request: TSHCodeRequest):
    """Generate complete codex entry."""
    entry = archivist.generate_tsh_codex_entry(request.tsh_code)
    return entry

@app.post("/api/batch-analyze")
async def batch_analyze(request: TSHCodeListRequest):
    """Batch analyze multiple TSH codes."""
    results = archivist.batch_analyze(request.tsh_codes)
    return results

@app.post("/api/drift-analysis")
async def drift_analysis(request: TSHCodeListRequest):
    """Run temporal drift analysis."""
    results = archivist.run_drift_analysis(request.tsh_codes)
    return results

@app.get("/api/compound/{tsh_code}")
async def get_compound(tsh_code: str):
    """Get all data for a specific compound."""
    entry = archivist.generate_tsh_codex_entry(tsh_code)
    return entry

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)