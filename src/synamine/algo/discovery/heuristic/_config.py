"""Configuration for Heuristic Miner discovery."""

from __future__ import annotations

from dataclasses import dataclass

from synamine.algo.discovery._base import DiscoveryConfig


@dataclass(frozen=True, slots=True)
class HeuristicConfig(DiscoveryConfig):
    """Configuration for Heuristic Miner discovery algorithm."""

    dependency_threshold: float = 0.5
    and_threshold: float = 0.65
    loop_two_threshold: float = 0.5
