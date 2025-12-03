import json

with open('super_hands_data.json', 'r') as f:
    data = json.load(f)

hands = data['hands']

# Sort by odds DESCENDING (highest odds = rarest)
hands_by_odds_desc = sorted(hands, key=lambda x: x['odds'], reverse=True)

print("CORRECT ORDER - Sorted by odds (DESCENDING = rarest first):")
print("=" * 80)
for i, h in enumerate(hands_by_odds_desc, 1):
    print(f"{i:2}. {h['name']:40} odds: 1 in {h['odds']:>20,.1f}")
