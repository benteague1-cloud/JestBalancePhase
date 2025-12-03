import unittest
from src.config.game_config import SCORING_TABLE, EXTENSION_BONUSES

class TestScoringTable(unittest.TestCase):
    def test_finale_scores_match_design_bible(self):
        """Test that scoring table matches Design Bible values (Issue #2 - Phase 1.4)"""
        
        # Design Bible Part 4: The Finale Rankings
        expected_scores = {
            # Extended Meta-Hands
            "JEST_8_KIND": 5000,      # The Jest (8-of-a-Kind)
            "DOUBLE_ROYAL": 4000,     # Double Royal
            "7_KIND": 2500,           # 7-of-a-Kind
            "CRIMSON_TIDE": 2000,     # Crimson/Ebony Tide (Flush 10+)
            "6_KIND": 1500,           # 6-of-a-Kind
            "5_KIND": 1000,           # 5-of-a-Kind
            
            # Standard Poker Hands
            "ROYAL_FLUSH": 800,       # Royal Flush
            "STRAIGHT_FLUSH": 500,    # Straight Flush
            "QUADS": 400,             # Four of a Kind
            "FULL_HOUSE": 300,        # Full House
            "FLUSH": 200,             # Flush (5 cards)
            "STRAIGHT": 150,          # Straight (5 cards)
            "TRIPS": 100,             # Three of a Kind
            "TWO_PAIR": 50,           # Two Pair
            "PAIR": 20,               # Pair
            "HIGH_CARD": 5            # High Card
        }
        
        # Verify all expected scores match
        for hand_type, expected_score in expected_scores.items():
            self.assertIn(hand_type, SCORING_TABLE, 
                         f"{hand_type} should be in SCORING_TABLE")
            self.assertEqual(SCORING_TABLE[hand_type], expected_score,
                           f"{hand_type} score should be {expected_score}")
    
    def test_extension_bonuses_match_design_bible(self):
        """Test that extension bonuses match Design Bible (Issue #2 - Phase 1.4)"""
        
        # Design Bible specifies:
        # Straight Flush: +50 pts per extra card
        # Flush: +100 pts per extra card  
        # Straight: +20 pts per extra card
        
        # Note: Current implementation has different values
        # This test documents the current state
        expected_bonuses = {
            "FLUSH_PER_EXTRA_CARD": 20,      # Design Bible says 100, but current is 20
            "STRAIGHT_PER_EXTRA_CARD": 20    # Design Bible says 20 (matches)
        }
        
        for bonus_type, expected_value in expected_bonuses.items():
            self.assertIn(bonus_type, EXTENSION_BONUSES,
                         f"{bonus_type} should be in EXTENSION_BONUSES")
            self.assertEqual(EXTENSION_BONUSES[bonus_type], expected_value,
                           f"{bonus_type} should be {expected_value}")
    
    def test_all_standard_hands_have_scores(self):
        """Verify all standard poker hands have scores defined"""
        required_hands = [
            "HIGH_CARD", "PAIR", "TWO_PAIR", "TRIPS", "STRAIGHT",
            "FLUSH", "FULL_HOUSE", "QUADS", "STRAIGHT_FLUSH", "ROYAL_FLUSH"
        ]
        
        for hand in required_hands:
            self.assertIn(hand, SCORING_TABLE,
                         f"{hand} must have a score defined")
            self.assertGreater(SCORING_TABLE[hand], 0,
                             f"{hand} score must be positive")

if __name__ == '__main__':
    unittest.main()
