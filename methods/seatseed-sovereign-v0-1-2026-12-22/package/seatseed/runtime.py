
class ModelAdapter:
    """Optional interpretation interface. No model is needed to verify/compile evidence."""
    def identify(self):
        raise NotImplementedError
    def interpret(self, verified_seed, prompt):
        raise NotImplementedError

def validate_model_identity(identity):
    required = {"runtime","model_name","weights_sha256"}
    if not isinstance(identity,dict) or not required <= identity.keys():
        raise ValueError("model identity must include runtime, model_name, weights_sha256")
    h = identity["weights_sha256"]
    if not isinstance(h,str) or len(h)!=64 or any(c not in "0123456789abcdef" for c in h.lower()):
        raise ValueError("weights_sha256 must be a 64-character SHA-256 hex digest")
    return True
