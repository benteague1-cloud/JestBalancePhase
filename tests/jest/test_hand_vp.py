import unittest
from src.jest.game_session import GameSession
from src.config.game_config import WEIGHTING

class TestHandVP(unittest.TestCase):
    def test_hand_winner_receives_vp(self):
        """Test that hand winners receive VP (Issue #2 - Phase 1.2)"""
        session = GameSession(num_decks=2, seed=42)
        player_config = [
            {'name': 'Alice', 'type': 'Random'},
            {'name': 'Bob', 'type': 'Random'}
        ]
        
        # Run full game
        session.start_game(player_config)
        
        # Check that VP was awarded
        total_vp = sum(session.player_hand_vp.values())
        expected_vp_per_hand = WEIGHTING["HAND_WIN_VP"]
        expected_total = expected_vp_per_hand * 5  # 5 hands
        
        self.assertEqual(total_vp, expected_total, 
                        f"Total VP should be {expected_total} (5 hands × {expected_vp_per_hand} VP)")
        
        # At least one player should have VP
        self.assertTrue(any(vp > 0 for vp in session.player_hand_vp.values()),
                       "At least one player should have hand VP")

if __name__ == '__main__':
    unittest.main()
