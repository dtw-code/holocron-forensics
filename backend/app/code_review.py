"""Static pattern checks on pasted source. Owned by P1. Pure.

Line-based heuristics: they point at risky lines, they do not prove a bug.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

# (rule, label, severity, pattern, explanation, relatedTag)
RULES = [
    ("int-product", "Product may overflow int", "medium",
     r"\bint\s+\w+\s*=\s*\w+(\[\w+\])?\s*\*\s*\w+",
     "Two ints multiply as int before being stored. Use long long if values reach 1e5.",
     "OVERFLOW_SUSPECTED"),
    ("endl-flush", "endl flushes every time", "low",
     r"<<\s*(std::)?endl\b",
     "Use '\\n' for bulk output. Keep endl only for interactive problems.",
     "COMPLEXITY_TLE"),
    ("memset-full", "Whole array reset", "low",
     r"\bmemset\s*\(",
     "If this runs once per test case, many small tests can time out.",
     "COMPLEXITY_TLE"),
    ("int-max-add", "Arithmetic on INT_MAX", "medium",
     r"\bINT_MAX\s*[+*]|[+*]\s*INT_MAX\b",
     "Adding to INT_MAX overflows. Use a smaller sentinel or long long.",
     "OVERFLOW_SUSPECTED"),
    ("float-pow", "pow() on integers", "medium",
     r"(?<![\w.])pow\s*\(",
     "Floating-point pow can be off by one for large integers. Multiply in a loop.",
     "EDGE_CASE_BOUNDARY"),
]


def review(source: str) -> List[Dict[str, Any]]:
    findings = []
    for number, line in enumerate(source.splitlines(), start=1):
        code = line.split("//")[0]
        for rule, label, severity, pattern, explanation, tag in RULES:
            if re.search(pattern, code):
                findings.append({
                    "rule": rule, "label": label, "severity": severity, "line": number,
                    "snippet": line.strip()[:200], "explanation": explanation,
                    "relatedTag": tag,
                })
    return findings
