from __future__ import annotations

import random
from typing import List, Tuple

from .models import FighterRT, Punch, PUNCH as PUNCH_TABLE
from .fatigue import P_FAT

def hit_chance(attacker: FighterRT, punch: Punch, combo_index: int) -> int:
    """
    Base hit model without defence. Combo decay applies per punch index.
    Returns a percent 5..95.
    """
    s = attacker.stats
    base = 20 + 0.8 * s.OFC + PUNCH_TABLE[punch]["base_hit"]
    decay = 8 * combo_index  # 0,8,16,...
    chance = round(base - P_FAT(attacker) - decay)
    return max(5, min(95, chance))

def resolve_punch(attacker: FighterRT, defender: FighterRT, punch: Punch, combo_index: int, rng: random.Random) -> Tuple[bool, bool, int]:
    """
    Execute a single punch without defence.

    Returns:
      landed: bool
      was_miss: bool
      tempo_delta: int
    """
    chance = hit_chance(attacker, punch, combo_index)
    roll = rng.randint(1, 100)
    landed = roll <= chance
    if not landed:
        # first-miss grace is handled by the exchange executor; return a placeholder
        return False, True, 0

    # Landed, undefended → tempo per punch type
    base_tempo = {Punch.JAB: 6, Punch.CROSS: 9, Punch.HOOK: 10, Punch.UPPERCUT: 12}[punch]
    return True, False, base_tempo

def execute_exchange_minimal(
    attacker: FighterRT,
    defender: FighterRT,
    combo: List[Punch],
    initiative: int,
    rng: random.Random,
    max_punches: int = 6,
) -> Tuple[int, int, list[str]]:
    """
    No defences yet. Applies beats, decay, first-miss grace, and tempo gains.
    Returns: (new_initiative, beats_spent, log)
    """
    beats_spent = 0
    log: list[str] = []
    first_miss_used = False

    for i, p in enumerate(combo[:max_punches]):
        # spend beats
        beats_spent += int(PUNCH_TABLE[p]["beat_cost"])

        landed, was_miss, delta = resolve_punch(attacker, defender, p, i, rng)

        if was_miss:
            if first_miss_used:
                initiative -= 3  # subsequent miss penalty
                log.append(f"Miss on {p.name}: tempo -3 → {initiative}")
            else:
                first_miss_used = True
                log.append(f"Miss on {p.name}: grace (no tempo change)")
            continue

        # landed, undefended
        initiative += delta
        log.append(f"{p.name} landed: tempo +{delta} → {initiative}")

    return initiative, beats_spent, log
