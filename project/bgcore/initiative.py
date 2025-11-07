from __future__ import annotations

import random
from typing import Optional

from bgcore.models import FighterRT, Punch
from bgcore.models import PUNCH as PUNCH_TABLE
from bgcore.fatigue import P_FAT

# Round tuning
BEATS_PER_ROUND = 40
INIT_THRESHOLD = 10          # |initiative| <= T => neutral
MAX_PUNCHES_PER_EXCHANGE = 6
INIT_CAP = 100               # clamp for initiative meter

def update_initiative(current: int, delta: int) -> int:
    """
    Add a tempo delta to the initiative meter and clamp to [-INIT_CAP, +INIT_CAP].
    """
    x = current + delta
    if x > INIT_CAP:
        return INIT_CAP
    if x < -INIT_CAP:
        return -INIT_CAP
    return x

def beats_for(punch: Punch) -> int:
    """
    Beats consumed by a punch.
    """
    return int(PUNCH_TABLE[punch]["beat_cost"])

def tempo_from_outcome(
    punch: Punch,
    *,
    landed: bool,
    defended: Optional[str],   # 'block' | 'dodge' | 'counter' | None
    was_miss: bool,
    first_miss_grace_used: bool,
    stun_hit: bool,
) -> int:
    """
    Translate a single punch result into a tempo delta.

    Rules:
      - Landed AND undefended: JAB +6, CROSS +9, HOOK +10, UPPERCUT +12 (+3 if stun)
      - Successful block:      −2
      - Successful dodge:      −6
      - Successful counter:    −15
      - Miss: first miss 0, subsequent −3
    """
    if defended == "counter":
        return -15
    if defended == "dodge":
        return -6
    if defended == "block":
        return -2

    if was_miss:
        return 0 if not first_miss_grace_used else -3

    if landed:
        base = {
            Punch.JAB: 6,
            Punch.CROSS: 9,
            Punch.HOOK: 10,
            Punch.UPPERCUT: 12,
        }[punch]
        return base + (3 if stun_hit else 0)

    return 0

def seize_score(f: FighterRT, rng: random.Random) -> float:
    """
    Neutral-phase seize score.

    score = 0.4*SPD + 0.3*OFC + 0.2*CMP + 0.1*RIQ - P_FAT(f) + noise[-5,+5]
    """
    s = f.stats
    base = 0.4 * s.SPD + 0.3 * s.OFC + 0.2 * s.CMP + 0.1 * s.RIQ
    return base - P_FAT(f) + rng.uniform(-5.0, 5.0)
