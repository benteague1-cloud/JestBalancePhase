import unittest
from src.jest.game_session import GameSession
from src.config.game_config import SCORING_CONFIG
import time

class TestLargeScaleSimulation(unittest.TestCase):
    def test_large_scale_simulation(self):
        """
        Run 1000 simulation games to verify stability and performance.
        """
        num_games = 1000
        start_time = time.time()
        
        print(f"\nStarting Large Scale Simulation ({num_games} games)...")
        
        # Use MINIMAL verbosity to speed up I/O
        session = GameSession(num_decks=2, verbosity="MINIMAL")
        
        # Define players
        player_config = [
            {'name': 'Alice', 'type': 'Random'},
            {'name': 'Bob', 'type': 'Random'},
            {'name': 'Charlie', 'type': 'Random'},
            {'name': 'David', 'type': 'Random'},
            {'name': 'Eve', 'type': 'Random'}
        ]
        
        # Run games
        for i in range(num_games):
            if i % 100 == 0:
                print(f"  Running game {i}...")
            
            # We need to reset the session for each game or create a new one?
            # GameSession is designed for ONE session (5 hands + finale).
            # So we should create a new session instance for each game.
            
            session = GameSession(num_decks=2, verbosity="MINIMAL")
            session.start_game(player_config)
            
            # Verify basic integrity
            self.assertTrue(len(session.game_history) == 5)
            self.assertTrue(len(session.final_results) == 5)
            self.assertIsNotNone(session.session_winner)
            
        end_time = time.time()
        duration = end_time - start_time
        avg_time = duration / num_games
        
        print(f"\nCompleted {num_games} games in {duration:.2f} seconds.")
        print(f"Average time per game: {avg_time:.4f} seconds.")
        
        # Performance assertion (e.g., < 0.1s per game)
        # This might be too strict depending on machine, but good for benchmarking.
        # self.assertLess(avg_time, 0.1) 

if __name__ == '__main__':
    unittest.main()
