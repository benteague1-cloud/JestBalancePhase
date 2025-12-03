import unittest
from src.core.definitions import Card
from src.jest.portfolio_evaluator import PortfolioEvaluator

class TestPortfolioEvaluator(unittest.TestCase):
    def setUp(self):
        self.evaluator = PortfolioEvaluator()

    def test_evaluate_jest_8_kind(self):
        """Test detection of Jest 8-of-a-kind (Highest Priority)"""
        # Create 8 Kings + junk
        cards = [Card("King", "Hearts")] * 8 + [Card("2", "Clubs")]
        # Note: In reality cards are unique objects, but for logic testing this is fine 
        # as long as the engine doesn't rely on object identity for grouping.
        # Actually, our engine might rely on unique cards for standard hands, 
        # but for N-kind check we just count ranks.
        
        score, breakdown = self.evaluator.evaluate_collection(cards)
        
        self.assertEqual(score, 5000 + 5) # 5000 for 8-kind + 5 for High Card (2)
        self.assertEqual(len(breakdown), 2)
        self.assertEqual(breakdown[0]["hand"], "JEST_8_KIND")
        self.assertEqual(breakdown[1]["hand"], "HIGH_CARD")

    def test_evaluate_crimson_tide(self):
        """Test detection of Crimson Tide (10+ Flush)"""
        # Create 10 Hearts
        ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "Jack"]
        cards = [Card(r, "Hearts") for r in ranks]
        
        score, breakdown = self.evaluator.evaluate_collection(cards)
        
        self.assertEqual(score, 2000)
        self.assertEqual(breakdown[0]["hand"], "CRIMSON_TIDE")

    def test_evaluate_standard_hands(self):
        """Test detection of standard poker hands (Full House, etc.)"""
        # Full House: 3 Kings, 2 Queens
        cards = [
            Card("King", "Hearts"), Card("King", "Diamonds"), Card("King", "Clubs"),
            Card("Queen", "Hearts"), Card("Queen", "Spades")
        ]
        
        score, breakdown = self.evaluator.evaluate_collection(cards)
        
        self.assertEqual(score, 300) # Full House
        self.assertEqual(breakdown[0]["hand"], "FULL_HOUSE")

    def test_mixed_collection(self):
        """Test a mix of hands: Quads + Pair"""
        # Quads (4 Aces) + Pair (2 Twos)
        cards = [
            Card("Ace", "Hearts"), Card("Ace", "Diamonds"), Card("Ace", "Clubs"), Card("Ace", "Spades"),
            Card("2", "Hearts"), Card("2", "Clubs")
        ]
        
        score, breakdown = self.evaluator.evaluate_collection(cards)
        
        # Quads (400) + Pair (20) = 420
        # Now that we correctly extract only 4 cards for Quads, the 2 remaining cards form a Pair
        self.assertEqual(score, 420)
        self.assertEqual(breakdown[0]["hand"], "QUADS")
        self.assertEqual(breakdown[1]["hand"], "PAIR")


    def test_greedy_choice(self):
        """Test that it chooses the higher value hand when overlapping"""
        # 6 Kings. 
        # Could be 6-of-a-kind (1500) OR Quads (400) + Pair (20).
        # 1500 > 420. Should choose 6-of-a-kind.
        cards = [Card("King", "Hearts")] * 6
        
        score, breakdown = self.evaluator.evaluate_collection(cards)
        
        self.assertEqual(score, 1500)
        self.assertEqual(breakdown[0]["hand"], "6_KIND")

    def test_two_pair_uses_exactly_four_cards(self):
        """Test that Two Pair uses exactly 4 cards, not 6 (Bug Fix)"""
        # Two Pair: 2 Aces + 2 Kings + 1 Queen (kicker)
        cards = [
            Card("Ace", "Hearts"), Card("Ace", "Diamonds"),
            Card("King", "Hearts"), Card("King", "Clubs"),
            Card("Queen", "Spades")
        ]
        
        score, breakdown = self.evaluator.evaluate_collection(cards)
        
        # Should be Two Pair (50) + High Card (5) = 55
        # NOT Two Pair using all 6 cards
        self.assertEqual(score, 55)
        self.assertEqual(breakdown[0]["hand"], "TWO_PAIR")
        self.assertEqual(len(breakdown[0]["cards"]), 4, "Two Pair should use exactly 4 cards")
        self.assertEqual(breakdown[1]["hand"], "HIGH_CARD")


if __name__ == '__main__':
    unittest.main()
