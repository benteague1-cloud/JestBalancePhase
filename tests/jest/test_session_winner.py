import unittest
from src.jest.game_session import GameSession
from src.config.game_config import WEIGHTING

class TestSessionWinner(unittest.TestCase):
    def test_session_winner_is_highest_total_score(self):
        """Test that session winner is determined by Hand VP + Finale Score (Issue #3 - Phase 1.3)"""
        session = GameSession(num_decks=2, seed=42)
        player_config = [
            {'name': 'Alice', 'type': 'Random'},
            {'name': 'Bob', 'type': 'Random'},
            {'name': 'Charlie', 'type': 'Random'}
        ]
        
        # Run full game
        session.start_game(player_config)
        
        # Verify total_score exists for each player
        self.assertIsNotNone(session.final_results, "final_results should be populated")
        
        for player_name in player_config:
            name = player_name['name']
            self.assertIn(name, session.final_results, f"{name} should be in final_results")
            
            result = session.final_results[name]
            self.assertIn('hand_vp', result, "Result should have hand_vp")
            self.assertIn('finale_score', result, "Result should have finale_score")
            self.assertIn('total_score', result, "Result should have total_score")
            
            # Verify total_score = hand_vp + finale_score
            expected_total = result['hand_vp'] + result['finale_score']
            self.assertEqual(result['total_score'], expected_total,
                           f"{name}'s total_score should equal hand_vp + finale_score")
        
        # Verify session winner is declared
        self.assertIsNotNone(session.session_winner, "Session winner should be declared")
        
        # Verify winner has highest total score
        winner_score = session.final_results[session.session_winner]['total_score']
        for player_name in player_config:
            name = player_name['name']
            player_score = session.final_results[name]['total_score']
            self.assertGreaterEqual(winner_score, player_score,
                                   f"Winner's score should be >= all other players")

if __name__ == '__main__':
    unittest.main()
