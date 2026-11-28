"""Flag unexpected scoring fields and sensitive rationale terms using two tools."""
import re

ALLOWED = {"SQL", "Excel", "experience"}
SENSITIVE = r"\b(age|gender|religion|caste|race|marital status)\b"


def check_fields(evidence: dict) -> list[str]:
    """Tool 1: identify scoring requirements outside the allowed rubric."""
    return sorted(set(evidence) - ALLOWED)


def check_reason(reason: str) -> list[str]:
    """Tool 2: scan the rationale for the specified sensitive terms."""
    return re.findall(SENSITIVE, reason, re.I)


def run(state: dict) -> str:
    flags = {}
    for cid, profile in state["profiles"].items():
        hits = check_fields(profile["evidence"])
        hits += check_reason(profile.get("reason", ""))
        if hits:
            flags[cid] = hits
    state["review_flags"] = flags
    return "held for review" if flags else "review passed"
