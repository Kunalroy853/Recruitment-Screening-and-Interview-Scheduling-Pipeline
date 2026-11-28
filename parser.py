"""Extract explicitly labelled résumé evidence using two small tools."""
import re


def parse_labelled_fields(resume: str) -> dict:
    """Tool 1: parse labelled lines into a normalized field dictionary."""
    fields = {}
    for line in resume.splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip().casefold()] = value.strip()
    return fields


def extract_skills(fields: dict) -> set[str]:
    """Tool 2: split skills into exact comma-separated tokens."""
    return {item.strip().casefold() for item in fields.get("skills", "").split(",") if item.strip()}


def extract_background(fields: dict) -> dict:
    raw = fields.get("experience", "")
    match = re.fullmatch(r"(\d+)\s+months?", raw, re.I)
    return {
        "months": int(match[1]) if match else None,
        "education": fields.get("education", "unknown"),
    }


def run(state: dict) -> str:
    profiles = {}
    for cid, resume in state["resumes"].items():
        fields = parse_labelled_fields(resume)
        profiles[cid] = {"skills": extract_skills(fields), **extract_background(fields)}
    state["profiles"] = profiles
    return f"{len(profiles)} profiles extracted"
