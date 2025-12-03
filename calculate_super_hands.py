"""Calculate all super hand probabilities and output as clean data."""

from math import comb
import json

TOTAL = comb(104, 20)

hands = []

# Broadway Overload
hands.append({"name": "Broadway Overload", "count": comb(40, 20)})

# 8oak + Royal
hands.append({"name": "8 of a Kind + 5-Card Royal Flush", "count": 5 * 4 * 16 * comb(84, 7)})

# 13-Card Royal Flush
hands.append({"name": "13-Card Royal Flush", "count": 4 * (2**13) * comb(78, 7)})

# All One Color
hands.append({"name": "All Red or All Black", "count": 2 * comb(52, 20)})

# 8 of a Kind
hands.append({"name": "8 of a Kind", "count": 13 * comb(96, 12)})

# Ten Pairs
hands.append({"name": "Ten Pairs (Perfect)", "count": comb(13, 10) * (comb(8, 2)**10)})

# 7 of a Kind
hands.append({"name": "7 of a Kind", "count": 13 * comb(8, 7) * comb(96, 13)})

# 12+ Card Flush
hands.append({"name": "12+ Card Flush", "count": 4 * comb(26, 12) * comb(78, 8)})

# 13-Card Straight
hands.append({"name": "13-Card Straight", "count": comb(13, 7) * (comb(8, 2)**7) * (8**6)})

# 6 of a Kind
hands.append({"name": "6 of a Kind", "count": 13 * comb(8, 6) * comb(96, 14)})

# Double 4oak
hands.append({"name": "Double Four of a Kind", "count": comb(13, 2) * (comb(8, 4)**2) * comb(88, 12)})

# Perfect Symmetry
hands.append({"name": "Perfect Symmetry (10 red, 10 black)", "count": comb(52, 10)**2})

# Sort by count (ascending = rarest first)
hands.sort(key=lambda x: x['count'])

# Add calculated fields
for h in hands:
    h['odds'] = TOTAL / h['count']
    h['probability'] = h['count'] / TOTAL

# Output
print(f"Total hands: {TOTAL:,}")
print()
for i, h in enumerate(hands, 1):
    print(f"{i:2}. {h['name']:40} | Count: {h['count']:>30,} | Odds: 1 in {h['odds']:>20,.1f}")

# Save to JSON
with open('super_hands_data.json', 'w') as f:
    json.dump({
        'total_hands': TOTAL,
        'hands': hands
    }, f, indent=2)

print("\nData saved to super_hands_data.json")
