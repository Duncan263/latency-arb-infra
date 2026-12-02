"""Configuration loading.

Rules enforced here:

- Structured configuration (hub, thresholds, windows) lives in YAML files.
- Secrets NEVER live in YAML: they are read from environment variables only,
  through :func:`get_secret`. Filled-in configs must not be committed
  (see docs/backup-policy.md).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

import yaml


class ConfigError(RuntimeError):
    pass


def load_config(path: str) -> Dict[str, Any]:
    """Load a YAML config file into a plain dict."""
    with open(path, "r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict):
        raise ConfigError(f"config root must be a mapping, got {type(data).__name__}")
    return data


def get_secret(name: str, *, required: bool = True) -> Optional[str]:
    """Read a secret from the environment. Secrets never come from files."""
    value = os.environ.get(name)
    if value is None and required:
        raise ConfigError(
            f"missing secret in environment: {name} "
            "(secrets are env-only by policy; see docs/backup-policy.md)"
        )
    return value


@dataclass
class DetectorConfig:
    threshold: float = 0.5         # minimum |gap| (price units) to emit a signal
    max_quote_age_ms: float = 500  # reject signals built on stale quotes


@dataclass
class LatencyConfig:
    window_size: int = 5000        # rolling samples kept per metric


@dataclass
class AppConfig:
    hub: str = "LD4"
    environment: str = "demo"
    detector: DetectorConfig = field(default_factory=DetectorConfig)
    latency: LatencyConfig = field(default_factory=LatencyConfig)


def build_app_config(data: Dict[str, Any]) -> AppConfig:
    """Map a raw config dict onto typed defaults.

    Unknown keys are ignored (forward compatible); bad types or
    non-positive values raise ConfigError.
    """
    cfg = AppConfig()
    if "hub" in data:
        cfg.hub = str(data["hub"])
    if "environment" in data:
        cfg.environment = str(data["environment"])
    detector = data.get("detector", {})
    latency = data.get("latency", {})
    if not isinstance(detector, dict) or not isinstance(latency, dict):
        raise ConfigError("'detector' and 'latency' must be mappings")
    if "threshold" in detector:
        cfg.detector.threshold = _positive_float(detector["threshold"], "detector.threshold")
    if "max_quote_age_ms" in detector:
        cfg.detector.max_quote_age_ms = _positive_float(
            detector["max_quote_age_ms"], "detector.max_quote_age_ms"
        )
    if "window_size" in latency:
        cfg.latency.window_size = _positive_int(latency["window_size"], "latency.window_size")
    return cfg


def _positive_float(value: Any, name: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ConfigError(f"{name} must be a number, got {value!r}")
    if result <= 0:
        raise ConfigError(f"{name} must be > 0, got {result}")
    return result


def _positive_int(value: Any, name: str) -> int:
    try:
        result = int(value)
    except (TypeError, ValueError):
        raise ConfigError(f"{name} must be an integer, got {value!r}")
    if result <= 0:
        raise ConfigError(f"{name} must be > 0, got {result}")
    return result
