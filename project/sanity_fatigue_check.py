# sanity_fatigue_check.py
from bgcore.models import Stats, FighterRT
from bgcore.fatigue import (
    k, F_eff, P_FAT,
    BR, clinch_reduce, passive_beat_recover,
    apply_between_round_recovery, apply_clinch_recovery, apply_passive_recovery,
)

# helpers
def mk_fighter(name, STA):
    s = Stats(OFC=65, DEF=60, RFX=62, CTR=58, SPD=64, POW=12, GRD=6, CMP=60, RIQ=66)
    return FighterRT(name=name, STA=STA, stats=s)

print("=== Mapping and penalties ===")
p = mk_fighter("P80", 80); p.F_raw = 40
a = mk_fighter("A40", 40); a.F_raw = 40
print("k(80) =", k(80))                  # expect 0.76
print("F_eff(P80) =", F_eff(p))          # expect 30.4
print("P_FAT(P80) =", P_FAT(p))          # expect 8
print("k(40) =", k(40))                  # expect 1.08
print("F_eff(A40) =", F_eff(a))          # expect 43.2
print("P_FAT(A40) =", P_FAT(a))          # expect 11

print("\n=== Bell recovery BR(STA) ===")
for sta in (85, 50, 35, 15):
    print(sta, "->", BR(sta))            # expect 20, 16, 14, 12

print("\nApply BR to F_raw=50")
b1 = mk_fighter("B85", 85); b1.F_raw = 50; apply_between_round_recovery(b1); print("STA85 ->", b1.F_raw)  # 30
b2 = mk_fighter("B35", 35); b2.F_raw = 50; apply_between_round_recovery(b2); print("STA35 ->", b2.F_raw)  # 36

print("\n=== Clinch and passive ===")
print("ClinchReduce(90) =", ClinchReduce(90))      # expect 13
print("ClinchReduce(10) =", ClinchReduce(10))      # expect 11
print("PassiveBeatRecover(80) =", PassiveBeatRecover(80))  # expect 2
print("PassiveBeatRecover(20) =", PassiveBeatRecover(20))  # expect 2

print("\n=== Same F_raw, different STA ===")
x1 = mk_fighter("X85", 85); x1.F_raw = 40
x2 = mk_fighter("X35", 35); x2.F_raw = 40
print("P_FAT(85) =", P_FAT(x1))          # expect 7
print("P_FAT(35) =", P_FAT(x2))          # expect 11
