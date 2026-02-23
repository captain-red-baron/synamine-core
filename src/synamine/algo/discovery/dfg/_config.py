"""Configuration for DFG discovery."""

from dataclasses import dataclass

from synamine.algo.discovery._base import DiscoveryConfig


@dataclass(frozen=True, slots=True)
class DfgConfig(DiscoveryConfig):
    """Configuration for DFG discovery algorithm."""

    pass
