"""Offline test doubles for transport-agnostic confirmation, snapshot and journaling tests."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

SUITE = Path(__file__).resolve().parents[2]


def _load_adapter(config_path: Path, profile: str, root: Path):
    """Resolve an offline fixture chosen by the invoking unit test."""
    profiles = json.loads(config_path.read_text(encoding="utf-8"))["adapters"]
    if profile not in profiles:
        raise ValueError("adapter profile is missing or invalid: " + profile)
    fixture = profiles[profile]
    roles = fixture.get("reference_roles")
    return (
        list(fixture["command"]),
        fixture.get("timeout_seconds", 30),
        frozenset(roles) if roles is not None else None,
        fixture.get("audio_capable", "reference_audio" in (roles or [])),
    )


def inject(module):
    module._load_adapter = _load_adapter
    module._flow_settings = lambda job: dict(job["parameters"])


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location(
        "fixture_production",
        SUITE / "skills/short-drama-produce/scripts/production_tool.py",
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    inject(module)
    raise SystemExit(module.main())
