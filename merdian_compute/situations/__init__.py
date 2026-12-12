"""merdian_compute.situations: pure rules of the MERIDIAN TRADE Situation Contracts.

S110_BUILD1_STAGE1. Standard library only. Importing this package reads no environment, opens no
client and touches no network. One implementation of each rule serves live emission and replay.

Implements SC-3 Premium Evolution v1 and the Fixed-Leg Premium Data Contract v1, frozen by the operator
on 2026-12-12 08:23 IST (project document id e44d7316-75a3-4b84-b81b-2a6944479ebb).
"""

from merdian_compute.situations import premium, readout  # noqa: F401

__all__ = ["premium", "readout"]
