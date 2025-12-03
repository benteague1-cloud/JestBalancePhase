import unittest
from unittest.mock import MagicMock
from src.core.definitions import Card
from src.jest.game_session import GameSession

class TestBetVisibility(unittest.TestCase):
    def test_card_face_up_attribute(self):
        """Test that Card has a face_up attribute (Issue #5 - Phase 3.4)"""
        # This will fail initially as Card doesn't have face_up
        try:
            c = Card("Ace", "Spades", face_up=False)
            self.assertFalse(c.face_up)
        except TypeError:
            self.fail("Card constructor should accept face_up argument")

    def test_game_state_text_shows_face_down(self):
        """Test that get_game_state_text indicates face down cards"""
        session = GameSession(num_decks=2)
        
        # Mock game
        mock_game = MagicMock()
        mock_game.community_cards = []
        
        # Create a face down card
        # We assume we've fixed Card by the time we run this part, or we mock it
        # But for TDD, we can just mock the object structure if Card isn't ready
        
        # Let's use a real Card if possible, but if it fails above, this will also fail.
        # So we can just mock the behavior we WANT.
        
        c_up = MagicMock()
        c_up.__str__.return_value = "Ace of Spades"
        c_up.face_up = True
        
        c_down = MagicMock()
        c_down.__str__.return_value = "King of Hearts"
        c_down.face_up = False
        
        mock_game.pot = [c_up, c_down]
        mock_game.players = []
        
        # We need to update get_game_state_text to check face_up
        # Current implementation just calls str(c)
        
        text = session.get_game_state_text(mock_game)
        
        # We expect the face down card to be marked
        # e.g. "King of Hearts (FD)" or just "(Face Down)" if we want to hide it?
        # In the text table (which is for the user/admin), we probably want to see what it is but know it's face down.
        # Or if it's a simulation log, we definitely want to know what it is.
        # "Face-Down Bets: Pure bluffing equity."
        
        self.assertIn("King of Hearts (FD)", text)
        self.assertIn("Ace of Spades", text)
        self.assertNotIn("Ace of Spades (FD)", text)

    def test_bet_action_sets_face_up(self):
        """Test that BET action correctly sets face_up attribute"""
        # We need to mock TexasHoldemGame or use a real one
        # Using real one is better but requires setup
        from src.core.game_logic import TexasHoldemGame
        from src.core.game_components import Player
        
        # Setup minimal game
        game = TexasHoldemGame(num_decks=1)
        p1 = Player("Alice")
        p1.collection = [Card("Ace", "Spades"), Card("King", "Hearts")]
        p1.hand = [Card("2", "Clubs"), Card("3", "Diamonds")] # Needs hand to be active
        game.players = [p1]
        game.pot = []
        
        # Mock get_action to return BET with face_up=False
        p1.get_action = MagicMock(return_value={'action': 'BET', 'card_index': 1, 'face_up': False})
        
        # We need to mock deck.cards_remaining to allow EXCHANGE check (though we are betting)
        # run_betting_round iterates players.
        # We need to make sure it runs once.
        
        # Mocking run_betting_round dependencies is hard because it's a loop.
        # But we can just call it.
        
        # We need to ensure valid_actions includes BET.
        # BET requires collection > 0 (True).
        
        game.run_betting_round()
        
        # Check pot
        self.assertEqual(len(game.pot), 1)
        card = game.pot[0]
        self.assertEqual(card.rank, "King")
        self.assertFalse(card.face_up)
        
        # Test default (True)
        p1.get_action = MagicMock(return_value={'action': 'BET', 'card_index': 0}) # Default face_up
        game.run_betting_round()
        
        self.assertEqual(len(game.pot), 2)
        card2 = game.pot[1]
        self.assertEqual(card2.rank, "Ace")
        self.assertTrue(card2.face_up)

if __name__ == '__main__':
    unittest.main()
