from pathlib import Path
from typing import Any, Dict, Tuple
import yaml


class ConfigValidationError(Exception):
    """Raised when config.yaml is missing required active toggles."""


def load_active_config(
    config_path: str = "config.yaml",
    allow_multiple: bool = False,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Loads config.yaml and validates active models and sampling strategies.

    Args:
        config_path: Path to the YAML configuration file.
        allow_multiple: If False, raises an error if more than one model or
          strategy is enabled. If True, returns dictionaries of all enabled
          items.

    Returns:
        A tuple of (active_models, active_strategies).
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with path.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}

    models = config.get("models", {})
    strategies = config.get("sampling_strategies", {})

    # Filter for items where enabled is explicitly True
    active_models = {
        name: cfg for name, cfg in models.items() if cfg.get("enabled") is True
    }
    active_strategies = {
        name: cfg
        for name, cfg in strategies.items()
        if cfg.get("enabled") is True
    }

    # Validate that at least one of each is enabled
    if not active_models:
        raise ConfigValidationError(
            "Validation failed: At least one model must have 'enabled: true'."
        )
    if not active_strategies:
        raise ConfigValidationError(
            "Validation failed: At least one sampling strategy must have"
            " 'enabled: true'."
        )

    # Optional: Enforce strict single-selection mode
    if not allow_multiple:
        if len(active_models) > 1:
            raise ConfigValidationError(
                f"Multiple models enabled ({list(active_models.keys())}), "
                "but allow_multiple=False."
            )
        if len(active_strategies) > 1:
            raise ConfigValidationError(
                "Multiple strategies enabled"
                f" ({list(active_strategies.keys())}), but"
                " allow_multiple=False."
            )

    return active_models, active_strategies


if __name__ == "__main__":
    try:
        # Change allow_multiple=True if you want to run batch comparisons
        models, strategies = load_active_config(
            "config.yaml", allow_multiple=False
        )

        # Unpack the single active model and strategy
        model_name, model_cfg = next(iter(models.items()))
        strategy_name, strategy_cfg = next(iter(strategies.items()))

        print(f"Loaded Model:    {model_name} ({model_cfg['model_name']})")
        print(
            f"Loaded Strategy: {strategy_name} (temp={strategy_cfg['temperature']})"
        )

    except (FileNotFoundError, yaml.YAMLError, ConfigValidationError) as e:
        print(f"Configuration Error: {e}")
