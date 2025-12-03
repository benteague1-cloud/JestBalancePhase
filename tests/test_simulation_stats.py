import unittest
from unittest.mock import MagicMock
import os
import json
import shutil
from src.utils.simulation_stats import SimulationStats

class TestSimulationStats(unittest.TestCase):
    def setUp(self):
        self.stats = SimulationStats()
        self.test_dir = "test_sim_results"
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_record_game(self):
        # Mock a game instance
        mock_game = MagicMock()
        p1 = MagicMock()
        p1.name = "Player 1"
        p2 = MagicMock()
        p2.name = "Player 2"
        mock_game.players = [p1, p2]

        # Record a game where Player 1 wins with a Flush
        self.stats.record_game(mock_game, "Player 1", "Flush")

        self.assertEqual(self.stats.total_games, 1)
        self.assertEqual(self.stats.player_stats["Player 1"]["wins"], 1)
        self.assertEqual(self.stats.player_stats["Player 2"]["wins"], 0)
        self.assertEqual(self.stats.player_stats["Player 1"]["hands_played"], 1)
        self.assertEqual(self.stats.player_stats["Player 2"]["hands_played"], 1)
        self.assertEqual(self.stats.player_stats["Player 1"]["hand_types"]["Flush"], 1)

    def test_get_summary(self):
        mock_game = MagicMock()
        p1 = MagicMock()
        p1.name = "Player 1"
        mock_game.players = [p1]

        self.stats.record_game(mock_game, "Player 1", "Straight")
        self.stats.record_game(mock_game, "Player 1", "Flush")

        summary = self.stats.get_summary()
        self.assertEqual(summary["total_games"], 2)
        self.assertEqual(summary["players"]["Player 1"]["wins"], 2)
        self.assertEqual(summary["players"]["Player 1"]["win_rate"], "100.00%")
        # Favorite hand should be one of them (order might vary if counts are equal, but let's check existence)
        self.assertIn(summary["players"]["Player 1"]["favorite_hand"], ["Straight", "Flush"])

    def test_export_to_json(self):
        mock_game = MagicMock()
        p1 = MagicMock()
        p1.name = "Player 1"
        mock_game.players = [p1]
        self.stats.record_game(mock_game, "Player 1", "Full House")

        filepath = self.stats.export_to_json(self.test_dir)
        self.assertTrue(os.path.exists(filepath))
        
        with open(filepath, 'r') as f:
            data = json.load(f)
            self.assertEqual(data["total_games"], 1)

    def test_export_to_csv(self):
        mock_game = MagicMock()
        p1 = MagicMock()
        p1.name = "Player 1"
        mock_game.players = [p1]
        self.stats.record_game(mock_game, "Player 1", "Full House")

        filepath = self.stats.export_to_csv(self.test_dir)
        self.assertTrue(os.path.exists(filepath))
        
        with open(filepath, 'r') as f:
            lines = f.readlines()
            self.assertEqual(len(lines), 2) # Header + 1 row

if __name__ == '__main__':
    unittest.main()
