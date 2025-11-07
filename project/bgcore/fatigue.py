from __future__ import annotations

from bgcore.models import FighterRT

def clamp(x: float | int, lo: float | int, hi: float | int) -> float | int:
    """
    Clamp a numeric value into a closed interval [lo, hi].

    Why:
      Prevents values drifting outside valid bounds. We use it for
      probabilities (0–100), fatigue (0–100), and other capped metrics.

    Args:
      x: The value to bound.
      lo: Lower bound (inclusive).
      hi: Upper bound (inclusive).

    Returns:
      x if lo <= x <= hi, otherwise the nearest bound (lo or hi).

    Examples:
      clamp(105, 0, 100) -> 100
      clamp(-3, 0, 100)  -> 0
      clamp(42, 0, 100)  -> 42
    """
    return max(lo, min(hi, x))

def lerp(a: float, b: float, t: float) -> float:
    """
    Linear interpolation between endpoints a and b by fraction t.

    Why:
      Turns a 0–1 fraction into a value between two endpoints.
      Conceptually useful for mapping stats to multipliers.

    Args:
      a: Start value (t=0 returns a).
      b: End value   (t=1 returns b).
      t: Fraction in [0, 1]. Values outside [0,1] extrapolate.

    Returns:
      a number on the line from a to b at position t.

    Examples:
      lerp(0, 10, 0.0) -> 0
      lerp(0, 10, 0.5) -> 5
      lerp(0, 10, 1.0) -> 10
    """
    return a + (b - a) * t

def k(STA: int) -> float:
    """
    Map static stamina STA (0..100) to a fatigue multiplier (1.4..0.6).

    High STA → smaller multiplier → same raw fatigue hurts less.
    Low  STA → larger multiplier → same raw fatigue hurts more.

    Formula uses linear interpolation:
      k = lerp(1.4, 0.6, STA/100)
      # identical to: 1.4 - 0.8 * (STA / 100)
    """
    return lerp(1.4, 0.6, STA / 100)

def F_eff(f: FighterRT) -> float:
    """
    Effective fatigue after scaling raw in-fight fatigue (F_raw) by STA.

    Why:
      Everyone accrues the SAME F_raw changes. STA only changes how
      punishing that feels. High STA reduces the impact.

    Args:
      f: The runtime fighter.

    Returns:
      A float: F_raw scaled by k(STA).
    """
    return f.F_raw * k(f.STA)

def P_FAT(f: FighterRT) -> int:
    """
    Convert effective fatigue into a roll penalty 0..25.

    Why:
      Combat rolls (hit, block, dodge, counter) subtract this penalty.
      It’s capped so fatigue can’t completely zero out skill.

    Args:
      f: Runtime fighter.

    Returns:
      Integer penalty in [0, 25], computed as round(F_eff/4) then clamped.
    """
    eff = F_eff(f)  # float
    return int(clamp(round(eff / 4), 0, 25))

def BR(STA: int) -> int:
    """
    Between-round fatigue reduction (bell rest).

    Model:
      Base drop R0 plus a small STA bias, then clamped so extremes stay sane.

      BR = clamp( round(16 + 0.12 * (STA - 50)), 10, 22 )

    Args:
      STA: static stamina 1..100.

    Returns:
      Integer points to subtract from F_raw at the bell.
    """
    return int(clamp(round(16 + 0.12 * (STA - 50)), 10, 22))

def clinch_reduce(STA: int) -> int:
    """
    In-fight clinch recovery (on successful clinch).

    Model:
      Base 12 with a mild STA bias (±10% across extremes).

      value = round(12 * (1 + 0.002 * (STA - 50)))

    Args:
      STA: static stamina 1..100.

    Returns:
      Integer points to subtract from F_raw when a clinch succeeds.
    """
    return round(12 * (1 + 0.002 * (STA - 50)))

def passive_beat_recover(STA: int) -> int:
    """
    Passive recovery on a beat where no punch was thrown.

    Model:
      Base 2 with a very small STA bias (±5% across extremes).
      Always at least 1.

      value = max(1, round(2 * (1 + 0.001 * (STA - 50))))
    """
    return max(1, round(2 * (1 + 0.001 * (STA - 50))))

def apply_between_round_recovery(f: FighterRT) -> None:
    """
    Subtract bell-rest recovery from F_raw and clamp to 0..100.
    """
    drop = BR(f.STA)
    f.F_raw = int(clamp(f.F_raw - drop, 0, 100))

def apply_clinch_recovery(f: FighterRT) -> None:
    """
    Subtract clinch recovery from F_raw (on successful clinch) and clamp.
    """
    drop = clinch_reduce(f.STA)
    f.F_raw = int(clamp(f.F_raw - drop, 0, 100))

def apply_passive_recovery(f: FighterRT) -> None:
    """
    Subtract passive per-beat recovery (when attacker didn't punch) and clamp.
    """
    drop = passive_beat_recover(f.STA)
    f.F_raw = int(clamp(f.F_raw - drop, 0, 100))

def cost_punch(f: FighterRT, kind: str) -> None:
    """
    Add fatigue cost for throwing a punch. Clamp to 0..100.

    Costs:
      jab +4, cross +7, hook +10, uppercut +12
    """
    table = {"jab": 4, "cross": 7, "hook": 10, "uppercut": 12}
    inc = table.get(kind.lower(), 0)
    f.F_raw = int(clamp(f.F_raw + inc, 0, 100))

def cost_defence(f: FighterRT, kind: str) -> None:
    """
    Add fatigue cost for a defence action. Clamp to 0..100.

    Costs:
      block +3, dodge +6, counter +8, guard +2, pressure +2
    """
    table = {"block": 3, "dodge": 6, "counter": 8, "guard": 2, "pressure": 2}
    inc = table.get(kind.lower(), 0)
    f.F_raw = int(clamp(f.F_raw + inc, 0, 100))

def cost_damage(f: FighterRT, dmg: int) -> None:
    """
    Add fatigue from taking damage. Clamp to 0..100.

    Model:
      F_raw += round(0.3 * damage)
    """
    inc = int(round(0.3 * max(0, dmg)))
    f.F_raw = int(clamp(f.F_raw + inc, 0, 100))









