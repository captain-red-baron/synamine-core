"""Configuration for Inductive Miner discovery."""

from __future__ import annotations

from dataclasses import dataclass

from synamine.algo.discovery._base import DiscoveryConfig


@dataclass(frozen=True, slots=True)
class InductiveConfig(DiscoveryConfig):
    """Configuration for Inductive Miner discovery algorithm."""

    pass
