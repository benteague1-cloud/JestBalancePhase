import unittest
from unittest.mock import MagicMock
from src.analysis.simulation_analyzer import SimulationAnalyzer

class TestSimulationAnalyzer(unittest.TestCase):
    def test_win_rate_calculation(self):
        """
        Verify that win rates are calculated correctly for each agent type/config.
        """
        # Mock Game History
        # 3 games:
        # 1. Winner: Alice (RandomAgent)
        # 2. Winner: Bob (CustomAgent)
        # 3. Winner: Alice (RandomAgent)
        
        history = [
            {"winner": "Alice", "agent_type": "RandomAgent", "agent_name": "Alice"},
            {"winner": "Bob", "agent_type": "CustomAgent", "agent_name": "Bob"},
            {"winner": "Alice", "agent_type": "RandomAgent", "agent_name": "Alice"}
        ]
        
        analyzer = SimulationAnalyzer(history)
        stats = analyzer.calculate_win_rates()
        
        # Alice: 2 wins / 3 games = 66.6%
        # Bob: 1 win / 3 games = 33.3%
        
        self.assertAlmostEqual(stats['Alice']['win_rate'], 0.6666, places=2)
        self.assertAlmostEqual(stats['Bob']['win_rate'], 0.3333, places=2)
        self.assertEqual(stats['Alice']['wins'], 2)
        self.assertEqual(stats['Bob']['wins'], 1)

    def test_agent_parameter_correlation(self):
        """
        Verify that we can correlate agent parameters (e.g., aggression) with outcomes.
        """
        # This requires the history to contain agent config details, 
        # or the analyzer to have access to the agent registry.
        # For now, let's assume the history includes 'agent_config' or we pass agents map.
        
        # Let's assume we pass the agent objects/configs to the analyzer or they are in history.
        # Based on Phase 2.1, we added 'agent_name' to history. 
        # We might need to pass the agent_registry to the analyzer to look up params.
        
        agent_registry = {
            "Alice": MagicMock(aggression=0.8, risk_tolerance=0.2),
            "Bob": MagicMock(aggression=0.2, risk_tolerance=0.8)
        }
        
        history = [
            {"winner": "Alice", "agent_name": "Alice"},
            {"winner": "Alice", "agent_name": "Alice"},
            {"winner": "Bob", "agent_name": "Bob"},
            {"winner": "Alice", "agent_name": "Alice"}
        ]
        
        analyzer = SimulationAnalyzer(history, agent_registry)
        correlations = analyzer.analyze_parameter_correlations("aggression")
        
        # High aggression (Alice) won 3/4
        # Low aggression (Bob) won 1/4
        # We expect a positive correlation or just a breakdown.
        # Let's just check that it groups them correctly.
        
        # Expected output structure: {0.8: {'wins': 3, 'total': 3}, 0.2: {'wins': 1, 'total': 1}}
        
        self.assertEqual(correlations[0.8]['wins'], 3)
        self.assertEqual(correlations[0.2]['wins'], 1)

if __name__ == '__main__':
    unittest.main()
