"""Base configuration for discovery algorithms."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DiscoveryConfig:
    """Base configuration for all discovery algorithms."""

    noise_threshold: float = 0.0
