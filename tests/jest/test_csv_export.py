import unittest
import os
import csv
from src.analysis.simulation_analyzer import SimulationAnalyzer

class TestCSVExport(unittest.TestCase):
    def setUp(self):
        self.test_file = "test_export.csv"
        
    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_export_to_csv(self):
        """
        Verify that simulation results can be exported to a CSV file.
        """
        history = [
            {
                "hand_number": 1,
                "winner": "Alice",
                "agent_name": "Alice",
                "agent_type": "RandomAgent",
                "results": [("Alice", "Full House"), ("Bob", "Pair")]
            },
            {
                "hand_number": 2,
                "winner": "Bob",
                "agent_name": "Bob",
                "agent_type": "CustomAgent",
                "results": [("Bob", "Flush"), ("Alice", "High Card")]
            }
        ]
        
        analyzer = SimulationAnalyzer(history)
        
        # We expect an export_to_csv method
        analyzer.export_to_csv(self.test_file)
        
        self.assertTrue(os.path.exists(self.test_file))
        
        with open(self.test_file, 'r', newline='') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]['winner'], "Alice")
            self.assertEqual(rows[0]['agent_type'], "RandomAgent")
            self.assertEqual(rows[1]['winner'], "Bob")

if __name__ == '__main__':
    unittest.main()
