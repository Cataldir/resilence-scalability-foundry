"""YAML configuration loading helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any, TypeVar

import yaml
from pydantic import BaseModel, ValidationError

from foundry_resilience_sim.models import ScenarioConfig, WorkloadIntake

ModelT = TypeVar("ModelT", bound=BaseModel)


class ConfigLoadError(ValueError):
    """Raised when a configuration file cannot be loaded or validated."""


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML mapping from disk."""

    try:
        with path.open("r", encoding="utf-8") as handle:
            loaded = yaml.safe_load(handle)
    except OSError as exc:
        raise ConfigLoadError(f"cannot read config file: {path}") from exc
    except yaml.YAMLError as exc:
        raise ConfigLoadError(f"invalid YAML in config file: {path}") from exc
    if not isinstance(loaded, dict):
        raise ConfigLoadError(f"config file must contain a mapping: {path}")
    return loaded


def load_model(path: Path, model_type: type[ModelT]) -> ModelT:
    """Load and validate a YAML mapping as a Pydantic model."""

    raw_config = load_yaml(path)
    try:
        return model_type.model_validate(raw_config)
    except ValidationError as exc:
        raise ConfigLoadError(f"config validation failed for {path}: {exc}") from exc


def load_scenario(path: Path) -> ScenarioConfig:
    """Load a simulator scenario."""

    return load_model(path, ScenarioConfig)


def load_workload_intake(path: Path) -> WorkloadIntake:
    """Load a capacity planning intake file."""

    return load_model(path, WorkloadIntake)
