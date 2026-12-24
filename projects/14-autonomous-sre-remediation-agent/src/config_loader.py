"""Loads externalized rules, playbooks, and policy configurations."""

import json
from pathlib import Path
from typing import Any, Dict


def load_json_config(path: Path) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def load_all_configs(config_dir: Path) -> Dict[str, Any]:
    return {
        "rules": load_json_config(config_dir / "rules.yml"),
        "playbooks": load_json_config(config_dir / "playbooks.yml"),
        "policies": load_json_config(config_dir / "policies.yml"),
    }
