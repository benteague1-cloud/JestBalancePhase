import unittest
from src.jest.game_session import GameSession
from src.core.definitions import Card, Joker

class TestGameSessionPersistence(unittest.TestCase):
    def test_shoe_depletion(self):
        """
        Verify that the main shoe is depleted across multiple hands.
        """
        # Initialize session with 1 deck (52 cards)
        session = GameSession(num_decks=1, joker_deck_list=[])
        
        initial_count = len(session.main_shoe.cards)
        self.assertEqual(initial_count, 52)
        
        # Run Hand 1 with 2 players
        # Consumption: 2 (P1) + 2 (P2) + 3 (Flop) + 1 (Turn) + 1 (River) = 9 cards
        # Run Hand 1 with 2 players
        # Consumption: 2 (P1) + 2 (P2) + 3 (Flop) + 1 (Turn) + 1 (River) = 9 cards
        session.run_hand(1, ["Alice", "Bob"])
        
        expected_remaining = 52 - 9
        self.assertEqual(len(session.main_shoe.cards), expected_remaining, "Deck should decrease by 9 cards after 1 hand")
        
        # Run Hand 2
        # Run Hand 2
        session.run_hand(2, ["Alice", "Bob"])
        expected_remaining -= 9
        self.assertEqual(len(session.main_shoe.cards), expected_remaining, "Deck should decrease by another 9 cards")

    def test_burnt_pile_accumulation(self):
        """
        Verify that cards from completed hands end up in the burnt pile.
        """
        session = GameSession(num_decks=1, joker_deck_list=[])
        
        # Run Hand 1
        # Run Hand 1
        session.run_hand(1, ["Alice", "Bob"])
        
        # Burnt pile should have 9 cards
        self.assertEqual(len(session.burnt_pile), 9)
        
        # Verify the cards in burnt pile are actual Card objects
        self.assertIsInstance(session.burnt_pile[0], Card)
        
        # Run Hand 2
        # Run Hand 2
        session.run_hand(2, ["Alice", "Bob"])
        
        # Burnt pile should now have 18 cards
        self.assertEqual(len(session.burnt_pile), 18)

    def test_joker_shoe_persistence(self):
        """
        Verify that the joker shoe is depleted.
        """
        # Create a joker deck with 5 jokers
        jokers = [Joker(f"Joker{i}", "Effect", "boost") for i in range(5)]
        session = GameSession(num_decks=1, joker_deck_list=jokers)
        
        # session.joker_shoe is None until first hand or manual init
        # For this test, we want to verify consumption, so let's run a hand first.
        # But we need to know initial count. We know it's 5 from the list.
        
        # Run Hand 1
        session.run_hand(1, ["Alice", "Bob"])
        
        # Now joker_shoe should be initialized and depleted
        self.assertIsNotNone(session.joker_shoe)
        
        # Consumption:
        # P1 Hole Joker: 1
        # P2 Hole Joker: 1
        # Flop Joker: 1
        # Turn Joker: 1
        # River Joker: 1
        # Total: 5 jokers
        
        self.assertEqual(len(session.joker_shoe.cards), 0, "Joker shoe should be empty after 1 hand")
        
if __name__ == '__main__':
    unittest.main()
