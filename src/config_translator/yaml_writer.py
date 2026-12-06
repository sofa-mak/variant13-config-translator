"""Serialize the translated configuration as readable YAML."""

import yaml


def render_yaml(configuration: dict[str, object]) -> str:
    """Return YAML while preserving Unicode characters and key order."""
    return yaml.safe_dump(
        configuration,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )
