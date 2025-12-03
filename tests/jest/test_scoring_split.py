import unittest
from unittest.mock import patch
from src.jest.game_session import GameSession
from src.config.game_config import SCORING_CONFIG, WEIGHTING

class TestScoringSplit(unittest.TestCase):
    def test_hand_finale_split_configurable(self):
        """
        Verify that we can adjust the weighting of Hand VP vs Finale Score.
        """
        # Default is Hand VP = 50, Finale Multiplier = 1.0
        
        # We want to test changing these values.
        # Since they are in a config file, we should mock them or allow injection.
        # GameSession uses WEIGHTING["HAND_WIN_VP"] and SCORING_CONFIG["FINALE_MULTIPLIER"] (if we add it).
        
        # Let's assume we modify GameSession to accept scoring_config override or we patch the config.
        
        new_scoring = {"HAND_WIN_VP": 100, "FINALE_MULTIPLIER": 0.5}
        
        with patch.dict('src.config.game_config.SCORING_CONFIG', new_scoring):
                session = GameSession(num_decks=1)
                
                # Mock a hand win
                # We can't easily mock the whole run_hand logic without running it.
                # But we can check if GameSession uses the values.
                
                # Let's manually trigger the scoring logic if possible, or just check if it reads from config.
                # Better: Run a minimal hand/finale sequence.
                
                # Mock game.determine_winner to return Alice
                with patch('src.core.game_logic.TexasHoldemGame.determine_winner') as mock_winner:
                    mock_winner.return_value = ("Alice", "High Card", [("Alice", "High Card"), ("Bob", "Low Card")])
                    
                    # Initialize agents and collections manually since we skip start_game
                    from src.jest.agents import RandomAgent
                    session.agents = {"Alice": RandomAgent("Alice"), "Bob": RandomAgent("Bob")}
                    session.player_collections = {"Alice": [], "Bob": []}

                    # Run hand 1
                    session.run_hand(1, ["Alice", "Bob"])
                    
                    # Check Alice's VP
                    # Should be 100 (from new_weighting)
                    self.assertEqual(session.player_hand_vp["Alice"], 100)
                    
                    # Now check Finale scoring
                    # Mock PortfolioEvaluator to return 1000 points
                    with patch('src.jest.portfolio_evaluator.PortfolioEvaluator.evaluate_collection') as mock_eval:
                        mock_eval.return_value = (1000, [])
                        
                        scores = session.run_finale()
                        
                        # Alice's finale score should be 1000 * 0.5 = 500
                        # But wait, run_finale returns the raw score from evaluator?
                        # We need to apply the multiplier inside run_finale.
                        
                        # If run_finale returns the *adjusted* score, then 500.
                        # If it returns raw, we need to check final_results.
                        
                        final_score = session.final_results["Alice"]["finale_score"]
                        self.assertEqual(final_score, 500)

if __name__ == '__main__':
    unittest.main()
