"""Verify super hand probability calculations."""

from math import comb

# Total possible 20-card hands from 104 cards (2 decks)
TOTAL = comb(104, 20)

print("=" * 80)
print("SUPER HAND PROBABILITIES - VERIFICATION")
print("=" * 80)
print(f"Total possible 20-card hands: {TOTAL:,}")
print()

# Calculate all hands
hands = []

# 8 of a Kind + 5-Card Royal Flush
count = 5 * 4 * (2**4) * comb(84, 7)
hands.append(("8 of a Kind + 5-Card Royal Flush", count))

# 13-Card Royal Flush
count = 4 * (2**13) * comb(78, 7)
hands.append(("13-Card Royal Flush", count))

# 8 of a Kind
count = 13 * comb(96, 12)
hands.append(("8 of a Kind", count))

# Broadway Overload
count = comb(40, 20)
hands.append(("Broadway Overload", count))

# 7 of a Kind
count = 13 * comb(8, 7) * comb(96, 13)
hands.append(("7 of a Kind", count))

# 6 of a Kind
count = 13 * comb(8, 6) * comb(96, 14)
hands.append(("6 of a Kind", count))

# 13-Card Straight
count = comb(13, 7) * (comb(8, 2)**7) * (8**6)
hands.append(("13-Card Straight", count))

# Double Four of a Kind
count = comb(13, 2) * (comb(8, 4)**2) * comb(88, 12)
hands.append(("Double Four of a Kind", count))

# Ten Pairs
count = comb(13, 10) * (comb(8, 2)**10)
hands.append(("Ten Pairs", count))

# 12+ Card Flush
count = 4 * comb(26, 12) * comb(78, 8)
hands.append(("12+ Card Flush", count))

# Perfect Symmetry
count = comb(52, 10) * comb(52, 10)
hands.append(("Perfect Symmetry", count))

# All One Color
count = 2 * comb(52, 20)
hands.append(("All One Color", count))

# Sort by number of combinations (ascending = rarest first)
hands.sort(key=lambda x: x[1])

print("RANKED BY RARITY (rarest = fewest combinations):")
print("=" * 80)
print(f"{'Rank':<6} {'Hand Type':<40} {'Combinations':>20} {'Odds (1 in...)'}")
print("-" * 80)

for i, (name, cnt) in enumerate(hands, 1):
    odds = TOTAL / cnt
    print(f"{i:<6} {name:<40} {cnt:>20,} {odds:>20,.0f}")

print()
print("=" * 80)
print("DETAILED BREAKDOWN:")
print("=" * 80)

for i, (name, cnt) in enumerate(hands, 1):
    odds = TOTAL / cnt
    prob = cnt / TOTAL
    print(f"\n{i}. {name}")
    print(f"   Combinations: {cnt:,}")
    print(f"   Probability:  {prob:.6e}")
    print(f"   Odds:         1 in {odds:,.2f}")
