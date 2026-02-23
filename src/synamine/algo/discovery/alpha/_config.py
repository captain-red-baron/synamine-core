"""Configuration for Alpha Miner discovery."""

from __future__ import annotations

from dataclasses import dataclass

from synamine.algo.discovery._base import DiscoveryConfig


@dataclass(frozen=True, slots=True)
class AlphaConfig(DiscoveryConfig):
    """Configuration for Alpha Miner discovery algorithm."""

    pass
