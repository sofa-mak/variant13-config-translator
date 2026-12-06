"""Application-specific exceptions for the configuration translator."""


class ConfigError(ValueError):
    """Base class for errors reported by the translator."""


class ConfigSyntaxError(ConfigError):
    """Raised when source text does not match the language grammar."""


class EvaluationError(ConfigError):
    """Raised when a constant or expression cannot be evaluated."""
