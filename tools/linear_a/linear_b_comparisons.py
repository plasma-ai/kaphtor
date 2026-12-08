"""Source-level comparisons, independent of Linear B name classification."""

STATUSES = {"candidate", "speculative", "weak", "rejected", "held", "control"}


def validate_compared_forms(token: str, rows: list[dict]) -> None:
    """Require attributable comparisons and preserve distinct witnesses and readings."""
    if not isinstance(rows, list):
        raise TypeError(f"{token}: compared_forms must be a list")
    seen = set()
    for index, row in enumerate(rows):
        label = f"{token}.compared_forms[{index}]"
        if not isinstance(row, dict):
            raise TypeError(f"{label}: expected an object")
        for field in ("form", "language", "source", "attribution", "status", "note"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"{label}: missing or blank {field}")
        if "project_reading" in row:
            reading = row["project_reading"]
            if not isinstance(reading, dict):
                raise TypeError(f"{label}: expected a project_reading object")
            for field in ("reading", "type", "meaning", "confidence", "source"):
                if not isinstance(reading.get(field), str) or not reading[field].strip():
                    raise ValueError(f"{label}: missing or blank project_reading.{field}")
        if row["status"] not in STATUSES:
            raise ValueError(f"{label}: unknown status {row['status']!r}")
        key = tuple(row[k] for k in ("form", "language", "source", "attribution"))
        if key in seen:
            raise ValueError(f"{label}: duplicate comparison {key!r}")
        seen.add(key)
