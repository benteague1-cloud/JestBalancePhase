import unittest
from unittest.mock import MagicMock
from src.jest.game_session import GameSession
from src.core.definitions import Card

class TestTextTable(unittest.TestCase):
    def test_game_state_text_table(self):
        """Test that game state is correctly formatted as a text table (Issue #5 - Phase 3.3)"""
        
        session = GameSession(num_decks=2)
        
        # Mock a game state
        mock_game = MagicMock()
        mock_game.community_cards = [Card("Ace", "Spades"), Card("King", "Hearts")]
        mock_game.pot = [Card("2", "Clubs"), Card("3", "Diamonds")]
        
        # Mock players
        p1 = MagicMock()
        p1.name = "Alice"
        p1.hand = [Card("Queen", "Spades"), Card("Jack", "Spades")]
        p1.collection = [Card("10", "Spades")]
        p1.hole_joker = MagicMock()
        p1.hole_joker.__str__.return_value = "The Joker"
        
        p2 = MagicMock()
        p2.name = "Bob"
        p2.hand = [Card("9", "Hearts"), Card("8", "Hearts")]
        p2.collection = []
        p2.hole_joker = None
        
        mock_game.players = [p1, p2]
        
        # We expect a method like _get_game_state_text(game)
        # Since it's likely private or internal, we might test a public wrapper or just access it if Python allows.
        # Let's assume we implement a public helper or just test the log output if we can capture it.
        # But testing the string formatting directly is easier.
        
        # Let's define the expected method name: get_game_state_text(game)
        
        if not hasattr(session, 'get_game_state_text'):
            self.fail("GameSession should have get_game_state_text method")
        else:
            table_text = session.get_game_state_text(mock_game)
            
            # Verify content
            self.assertIn("Alice", table_text)
            self.assertIn("Bob", table_text)
            self.assertIn("Ace of Spades", table_text) # Community
            self.assertIn("2 of Clubs", table_text) # Pot
            self.assertIn("Queen of Spades", table_text) # Hand
            
            # Verify table structure (simple check for separators)
            self.assertIn("|", table_text)
            self.assertIn("-", table_text)

if __name__ == '__main__':
    unittest.main()
