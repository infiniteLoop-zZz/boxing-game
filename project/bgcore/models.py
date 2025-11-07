from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class Punch(Enum):
    JAB = auto()
    CROSS = auto()
    HOOK = auto()
    UPPERCUT = auto()


@dataclass
class Stats:
    OFC: int  # offensive accuracy
    DEF: int  # block skill
    RFX: int  # reflexes (dodge)
    CTR: int  # counter timing
    SPD: int  # movement speed
    POW: int  # punch power
    GRD: int  # guard quality
    CMP: int  # composure
    RIQ: int  # ring IQ


@dataclass
class FighterRT:
    name: str
    STA: int                 # static stamina (1–100)
    stats: Stats

    HP: int = 100           # fight health
    F_raw: int = 0          # in-fight fatigue meter (0–100)
    guard_buff: int = 0
    momentum: int = 0
    stunned: bool = False

    def __repr__(self) -> str:
        return (
            f"FighterRT(name={self.name!r}, STA={self.STA}, "
            f"HP={self.HP}, F_raw={self.F_raw})"
        )

# Punch data table
PUNCH = {
    Punch.JAB: {
        "fatigue_cost": 4,
        "base_hit": 15,
        "damage_range": (4, 6),
        "beat_cost": 1,
        "telegraph": 5,
    },
    Punch.CROSS: {
        "fatigue_cost": 7,
        "base_hit": 0,
        "damage_range": (7, 11),
        "beat_cost": 2,
        "telegraph": 10,
    },
    Punch.HOOK: {
        "fatigue_cost": 10,
        "base_hit": -5,
        "damage_range": (9, 14),
        "beat_cost": 2,
        "telegraph": 12,
    },
    Punch.UPPERCUT: {
        "fatigue_cost": 12,
        "base_hit": -8,
        "damage_range": (11, 16),
        "beat_cost": 3,
        "telegraph": 15,
    },
}

