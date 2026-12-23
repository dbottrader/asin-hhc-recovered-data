
import argparse, json
from .compiler import compile_bundle
from .signing import keygen, sign_manifest

def main():
    p=argparse.ArgumentParser(prog="seatseed")
    sub=p.add_subparsers(dest="cmd",required=True)
    v=sub.add_parser("verify"); v.add_argument("bundle"); v.add_argument("--out",default="./seatseed-out"); v.add_argument("--trusted-key")
    k=sub.add_parser("keygen"); k.add_argument("--out",default="./seat-identity")
    s=sub.add_parser("sign-manifest"); s.add_argument("manifest"); s.add_argument("private_key"); s.add_argument("--out",default="manifest.sig.json")
    a=p.parse_args()
    if a.cmd=="verify": result=compile_bundle(a.bundle,a.out,a.trusted_key)
    elif a.cmd=="keygen": result=keygen(a.out)
    else: sign_manifest(a.manifest,a.private_key,a.out); result={"signature_file":a.out}
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
