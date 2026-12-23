
from dataclasses import dataclass

ALLOWED = {"CAPTURE","PRESERVE","VERIFY","RECONSTRUCT","DELIBERATE","WITNESS","PUBLISH","RECALL"}
LOCAL_READ_ONLY = {"CAPTURE","PRESERVE","VERIFY","RECONSTRUCT","RECALL"}

@dataclass(frozen=True)
class Capability:
    principal: str
    stages: tuple
    actions: tuple
    human_approved: bool = False

def authorize(stage, action, capability=None):
    if stage not in ALLOWED:
        return False, "UNKNOWN_STAGE"
    if stage in LOCAL_READ_ONLY and action in {"read","write_local_derivative"}:
        return True, "LOCAL_SCOPE"
    if capability is None:
        return False, "DENY_NO_CAPABILITY"
    if stage not in capability.stages or action not in capability.actions:
        return False, "DENY_OUT_OF_SCOPE"
    if action in {"publish","send","transfer","settle","delete","deploy"} and not capability.human_approved:
        return False, "DENY_HUMAN_APPROVAL_REQUIRED"
    return True, "AUTHORIZED"

def enforce(stage, action, capability=None):
    ok, reason = authorize(stage, action, capability)
    if not ok:
        raise PermissionError(reason)
    return reason
