"""Transparent baseline metrics. Heuristics are signals, not truth judgments."""
import re
from collections import Counter
from .schemas import EvaluateIn

WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
NUMBER = re.compile(r"\b\d+(?:\.\d+)?\b")
CERTAINTY = re.compile(r"\b(always|never|guaranteed|certainly|undoubtedly|proves)\b", re.I)


def normalize(text: str) -> str:
    return " ".join(WORD.findall(text.lower()))


def token_f1(expected: str, actual: str) -> float:
    a, b = Counter(normalize(expected).split()), Counter(normalize(actual).split())
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    common = sum((a & b).values())
    precision, recall = common / sum(b.values()), common / sum(a.values())
    return 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)


def evaluate(payload: EvaluateIn) -> dict:
    metrics = {}
    if payload.expected is not None:
        exact = float(normalize(payload.expected) == normalize(payload.actual))
        metrics["exact_match"] = {"score": exact, "explanation": "Normalized expected and actual text are equal." if exact else "Normalized expected and actual text differ."}
        overlap = token_f1(payload.expected, payload.actual)
        metrics["token_overlap_f1"] = {"score": round(overlap, 4), "explanation": "Lexical token F1; this does not measure meaning."}
    if payload.required_terms:
        text = normalize(payload.actual)
        found = [term for term in payload.required_terms if normalize(term) in text]
        score = len(found) / len(payload.required_terms)
        metrics["required_terms"] = {"score": round(score, 4), "explanation": f"Found {len(found)} of {len(payload.required_terms)} required terms."}
    flags = []
    if payload.reference_context is None:
        if NUMBER.search(payload.actual):
            flags.append("Contains numeric claims but no reference context was supplied; verify manually.")
        if CERTAINTY.search(payload.actual):
            flags.append("Contains strong certainty language; review whether the evidence supports it.")
    else:
        flags.append("Reference context supplied. This baseline does not verify entailment; use a grounded evaluator or human review.")
    scores = [m["score"] for m in metrics.values()]
    return {"overall_score": round(sum(scores) / len(scores), 4) if scores else 0.0, "metrics": metrics, "flags": flags}
