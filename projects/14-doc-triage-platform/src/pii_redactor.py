import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Sequence, Tuple


class PolicyError(ValueError):
    """Raised when the PII policy configuration is missing or invalid."""


@dataclass(frozen=True)
class CompiledRule:
    name: str
    pattern: re.Pattern
    replacement: str


def load_policy_rules(policy_path: Path) -> List[CompiledRule]:
    if not policy_path.exists() or not policy_path.is_file():
        raise PolicyError(f"PII policy file not found: {policy_path}")

    try:
        raw_data = json.loads(policy_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PolicyError(f"Failed to parse PII policy JSON: {exc}") from exc

    if not isinstance(raw_data, dict) or not isinstance(raw_data.get("rules"), list):
        raise PolicyError("PII policy must be a JSON object with a 'rules' list.")

    compiled: List[CompiledRule] = []
    for idx, item in enumerate(raw_data["rules"]):
        if not isinstance(item, dict):
            raise PolicyError(f"Rule at index {idx} must be an object.")

        enabled = item.get("enabled", True)
        if not isinstance(enabled, bool):
            raise PolicyError(f"Rule at index {idx} 'enabled' must be a boolean.")
        if not enabled:
            continue

        name = item.get("name")
        pattern_str = item.get("pattern")
        replacement = item.get("replacement")

        if not isinstance(name, str) or not name.strip():
            raise PolicyError(f"Rule at index {idx} must have a non-empty string 'name'.")
        if not isinstance(pattern_str, str) or not pattern_str.strip():
            raise PolicyError(f"Rule '{name}' must have a non-empty string 'pattern'.")
        if not isinstance(replacement, str):
            raise PolicyError(f"Rule '{name}' must have a string 'replacement'.")

        try:
            regex = re.compile(pattern_str)
        except re.error as exc:
            raise PolicyError(f"Invalid regex in rule '{name}': {exc}") from exc

        compiled.append(CompiledRule(name=name.strip(), pattern=regex, replacement=replacement))

    return compiled


def redact_text(text: str, rules: Sequence[CompiledRule]) -> Tuple[str, List[str]]:
    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    cleaned = text
    redacted_entities: List[str] = []

    for rule in rules:
        if rule.pattern.search(cleaned):
            cleaned = rule.pattern.sub(rule.replacement, cleaned)
            redacted_entities.append(rule.name)

    return cleaned, redacted_entities


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[1]
    policy_file = base_dir / "config" / "pii_policy.json"
    active_rules = load_policy_rules(policy_file)
    sample = "Mail: anna@example.de, Tel: +49 30 1234567, IBAN: DE89370400440532013000"
    out_text, found = redact_text(sample, active_rules)
    print("Cleaned :", out_text)
    print("Entities:", found)
