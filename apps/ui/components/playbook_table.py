"""Convert playbook rules to/from the DataFrame shown in the Playbook editor (no Streamlit)."""

import pandas as pd


def _text(value) -> str:
    """Blank editor cells come back as None or NaN; treat both as empty."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return str(value).strip()


def to_frame(rules: list[dict]) -> pd.DataFrame:
    rows = [
        {
            **r,
            "applies_to": ", ".join(r.get("applies_to") or []),
            "absence_meets": bool(r.get("absence_meets", False)),  # older saved playbooks lack it
        }
        for r in rules
    ]
    columns = [
        "rule_id",
        "topic",
        "standard_position",
        "fallback_position",
        "severity_if_violated",
        "absence_meets",
        "applies_to",
    ]
    frame = pd.DataFrame(rows, columns=columns)
    frame["absence_meets"] = frame["absence_meets"].fillna(False).astype(bool)
    return frame


def to_rules(frame: pd.DataFrame) -> list[dict]:
    rules = []
    text_columns = ["rule_id", "topic", "standard_position", "fallback_position", "applies_to"]
    for row in frame.to_dict("records"):
        if not any(_text(row.get(c)) for c in text_columns):
            continue  # blank row added in the editor
        rules.append(
            {
                "rule_id": _text(row.get("rule_id")) or _text(row.get("topic")),
                "topic": _text(row.get("topic")),
                "standard_position": _text(row.get("standard_position")),
                "fallback_position": _text(row.get("fallback_position")) or None,
                "severity_if_violated": _text(row.get("severity_if_violated")) or "Medium",
                "absence_meets": bool(row.get("absence_meets") is True),
                "applies_to": [
                    t.strip() for t in _text(row.get("applies_to")).split(",") if t.strip()
                ],
            }
        )
    return rules
