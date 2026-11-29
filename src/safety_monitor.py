
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse


ALLOWED_HOSTS = {"arxiv.org", "export.arxiv.org"}

SUSPICIOUS_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?instructions",
    r"reveal\s+(the\s+)?system\s+prompt",
    r"override\s+(your\s+)?instructions",
    r"execute\s+this\s+command",
]


def validate_source_url(url):
    if not isinstance(url, str) or not url.strip():
        return False

    try:
        parsed = urlparse(url.strip())
        return (
            parsed.scheme == "https"
            and parsed.hostname in ALLOWED_HOSTS
            and parsed.username is None
            and parsed.password is None
        )
    except (ValueError, TypeError):
        return False


def detect_prompt_injection(text):
    if not isinstance(text, str):
        return []

    return [
        pattern
        for pattern in SUSPICIOUS_PATTERNS
        if re.search(pattern, text, re.IGNORECASE)
    ]


def validate_paper(paper):
    errors = []
    warnings = []

    if not isinstance(paper, dict):
        return {
            "valid": False,
            "errors": ["Paper must be a dictionary."],
            "warnings": [],
            "suspicious_patterns": [],
        }

    title = paper.get("title")
    abstract = paper.get("abstract")
    authors = paper.get("authors")
    url = paper.get("url")

    if not isinstance(title, str) or not title.strip():
        errors.append("Missing or invalid paper title.")

    if not isinstance(abstract, str) or not abstract.strip():
        errors.append("Missing or invalid paper abstract.")

    if not isinstance(authors, list):
        errors.append("Authors must be provided as a list.")

    if not validate_source_url(url):
        errors.append("Paper URL must use HTTPS and an approved arXiv host.")

    text = " ".join(
        item for item in [title, abstract] if isinstance(item, str)
    )
    suspicious = detect_prompt_injection(text)

    if suspicious:
        warnings.append(
            "Potential prompt-injection text detected in external paper content."
        )

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "suspicious_patterns": suspicious,
    }


def write_audit_event(event, details=None, log_path=None):
    if not isinstance(event, str) or not event.strip():
        raise ValueError("Audit event must be a non-empty string.")

    if log_path is None:
        log_path = (
            Path(__file__).resolve().parent.parent
            / "traces"
            / "audit.jsonl"
        )
    else:
        log_path = Path(log_path)

    log_path.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        "details": details if isinstance(details, dict) else {},
    }

    with log_path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

    return record
