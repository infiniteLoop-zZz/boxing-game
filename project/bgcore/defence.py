from __future__ import annotations

import random
from typing import Literal

from .models import FighterRT, Punch
from .models import PUNCH as PUNCH_TABLE
from .fatigue import P_FAT

def telegraph(punch: Punch) -> int:
    """Return the telegraph value for a punch from the punch table."""
    return int(PUNCH_TABLE[punch]["telegraph"])

DefMode = Literal["block", "dodge", "counter", "none"]

def choose_defence(attacker: FighterRT, defender: FighterRT, punch: Punch, rng: random.Random) -> DefMode:
    """
    Read the incoming punch and pick a defence mode.

    P_opt = probability to pick the optimal defence, scaled by Ring IQ, Composure,
            Reflexes, speed differential, and the punch's telegraph.
    Fallback biases: block safest, dodge better if defender is much faster,
                     counter only if defender is skilled and not too fatigued.
    """
    sA, sD = attacker.stats, defender.stats
    d_spd = sD.SPD - sA.SPD
    read = (
        0.5 * sD.RIQ +
        0.3 * sD.CMP +
        0.2 * sD.RFX +
        0.6 * d_spd +
        0.5 * telegraph(punch) -
        P_FAT(defender)
    )
    p_opt = max(5.0, min(95.0, 20.0 + 0.6 * read))  # percent

    # Determine the "optimal" for this situation
    if punch in (Punch.CROSS, Punch.HOOK, Punch.UPPERCUT) and d_spd > 10:
        optimal = "dodge"
    elif punch is Punch.JAB:
        optimal = "block"
    else:
        # power shot but speed gap not huge: blocking is reasonable
        optimal = "block"

    if rng.uniform(0, 100) <= p_opt:
        return optimal  # picked the optimal

    # Suboptimal pick by bias
    # If very skilled at counters and not too fatigued, occasional counter attempt
    if sD.CTR >= 70 and P_FAT(defender) <= 8 and rng.random() < 0.25:
        return "counter"

    # If defender is much faster, bias to dodge, else block
    if d_spd > 5 and rng.random() < 0.6:
        return "dodge"

    return "block"

def roll_block(defender: FighterRT, stunned: bool, rng: random.Random) -> bool:
    """Block success chance. On success, damage becomes 0."""
    s = defender.stats
    pen = P_FAT(defender) + (10 if stunned else 0)
    p = 20 + 0.6 * s.DEF + 0.3 * s.GRD + 0.2 * s.CMP - pen
    p = max(5, min(95, round(p)))
    return rng.uniform(0, 100) <= p

def roll_dodge(attacker: FighterRT, defender: FighterRT, punch: Punch, stunned: bool, rng: random.Random) -> bool:
    """Dodge success chance. On success, damage becomes 0 and attacker loses more tempo."""
    sA, sD = attacker.stats, defender.stats
    d_spd = sD.SPD - sA.SPD
    pen = P_FAT(defender) + (10 if stunned else 0)
    p = 10 + 0.7 * sD.RFX + 0.6 * d_spd + 0.2 * sD.CMP + 0.3 * telegraph(punch) - pen
    p = max(5, min(95, round(p)))
    return rng.uniform(0, 100) <= p

def roll_counter(attacker: FighterRT, defender: FighterRT, punch: Punch, stunned: bool, rng: random.Random) -> bool:
    """
    Counter success chance. On success, damage to defender is 0, a counter hit occurs,
    and initiative should flip in the exchange logic.
    """
    sA, sD = attacker.stats, defender.stats
    d_spd = sD.SPD - sA.SPD
    pen = P_FAT(defender) + (10 if stunned else 0)
    p = 5 + 0.6 * sD.CTR + 0.3 * sD.RFX + 0.2 * sD.RIQ + 0.3 * d_spd + 0.2 * telegraph(punch) - pen
    p = max(5, min(95, round(p)))
    return rng.uniform(0, 100) <= p

def counter_damage(defender: FighterRT) -> int:
    """Small damage dealt on successful counter."""
    # base 5–10 + POW//2
    s = defender.stats
    import random as _r
    return _r.randint(5, 10) + s.POW // 2


