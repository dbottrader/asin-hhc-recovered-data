
import json, tempfile, unittest, hashlib
from pathlib import Path
from seatseed.asnb3 import encode, verify, verify_sender_chains, GENESIS
from seatseed.compiler import compile_bundle
from seatseed.governance import authorize
from seatseed.canonical import canonical_bytes

class SeatSeedTests(unittest.TestCase):
    def test_asnb_roundtrip(self):
        p=encode("▲",1,GENESIS,'{"task":"replay"}')
        self.assertEqual(verify(p,1,GENESIS)["status"],"MATCH")
    def test_tamper_rejected(self):
        p=encode("▲",1,GENESIS,'{"task":"replay"}').replace("replay","refuse")
        self.assertEqual(verify(p)["status"],"REJECT")
    def test_sequence_gap_preserved(self):
        p=encode("▲",2,"1"*16,'{"task":"second"}')
        rows,gaps=verify_sender_chains([{"sender":"s","envelope":p,"artifact_ref":"x:1"}])
        self.assertEqual(gaps[0]["status"],"GAP")
    def test_duplicate_manifest_path(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); data=b"x"; (root/"x").write_bytes(data)
            m={"format":"seatseed-bundle/1","bundle_id":"t","protocols":[],
               "artifacts":[{"path":"x","sha256":hashlib.sha256(data).hexdigest(),"kind":"raw"},
                            {"path":"x","sha256":hashlib.sha256(data).hexdigest(),"kind":"raw"}]}
            (root/"manifest.json").write_bytes(canonical_bytes(m))
            report=compile_bundle(root,root/"out")
            seed=json.loads((root/"out/seat-seed.json").read_text())
            self.assertTrue(any(x["status"]=="DUPLICATE_MANIFEST_PATH" for x in seed["unresolved"]))
    def test_offline_compile_deterministic(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=encode("●",1,GENESIS,'{"verdict":"PASS"}')
            raw=(json.dumps({"sender":"seat-a","envelope":p})+"\n").encode()
            (root/"a.jsonl").write_bytes(raw)
            m={"format":"seatseed-bundle/1","bundle_id":"x","protocols":["ASNB/3"],
               "artifacts":[{"path":"a.jsonl","sha256":hashlib.sha256(raw).hexdigest(),"kind":"asnb3_jsonl"}]}
            (root/"manifest.json").write_bytes(canonical_bytes(m))
            compile_bundle(root,root/"o1"); compile_bundle(root,root/"o2")
            self.assertEqual((root/"o1/seat-seed.json").read_bytes(),(root/"o2/seat-seed.json").read_bytes())
    def test_consequential_action_denied_without_capability(self):
        self.assertFalse(authorize("PUBLISH","publish")[0])

if __name__=="__main__": unittest.main()
