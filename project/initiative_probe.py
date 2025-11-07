from bgcore.models import Stats, FighterRT, Punch
from bgcore.combat import execute_exchange_minimal
from bgcore.defence import choose_defence, roll_block, roll_dodge, roll_counter
import random

s = Stats(OFC=65, DEF=60, RFX=62, CTR=58, SPD=64, POW=12, GRD=6, CMP=60, RIQ=66)
p = FighterRT("Player", 80, s)
a = FighterRT("AI", 40, s)

rng = random.Random(123)

# Minimal exchange (no defence yet)
initiative = 12
combo = [Punch.JAB, Punch.CROSS, Punch.HOOK]
initiative, spent, log = execute_exchange_minimal(p, a, combo, initiative, rng)
print("spent beats:", spent)
print("new initiative:", initiative)
print("\n".join(log))

# Defence probe: choose a mode, then roll that mode only
mode = choose_defence(p, a, Punch.CROSS, rng)  # attacker=p, defender=a
print("chosen mode vs CROSS:", mode)

if mode == "block":
    print("block success?", roll_block(a, stunned=False, rng=rng))
elif mode == "dodge":
    print("dodge success?", roll_dodge(p, a, Punch.CROSS, stunned=False, rng=rng))
elif mode == "counter":
    print("counter success?", roll_counter(p, a, Punch.CROSS, stunned=False, rng=rng))
else:
    print("no defence chosen")
