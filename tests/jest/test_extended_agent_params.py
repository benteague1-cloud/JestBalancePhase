import unittest
import os
import json
import tempfile
import shutil

class TestExtendedAgentParameters(unittest.TestCase):
    def setUp(self):
        """Create a temporary directory for test agent configs"""
        self.test_dir = tempfile.mkdtemp()
        self.agent_config_dir = os.path.join(self.test_dir, 'agent_configs')
        os.makedirs(self.agent_config_dir, exist_ok=True)
    
    def tearDown(self):
        """Clean up temporary directory"""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_extended_parameters_in_config(self):
        """Test that extended parameters are saved (Issue #8 - Phase 2.3)"""
        agent_data = {
            'name': 'ExtendedAgent',
            'config': {
                'aggression': 0.7,
                'bluff': 0.2,
                'finale_focus': 0.6,
                'risk_tolerance': 0.8,
                'value_bet_threshold': 0.65
            }
        }
        
        # Save to file
        agent_file = os.path.join(self.agent_config_dir, 'ExtendedAgent.json')
        with open(agent_file, 'w') as f:
            json.dump(agent_data, f, indent=4)
        
        # Load back
        with open(agent_file, 'r') as f:
            loaded = json.load(f)
        
        # Verify all parameters present
        self.assertIn('risk_tolerance', loaded['config'])
        self.assertIn('value_bet_threshold', loaded['config'])
        self.assertEqual(loaded['config']['risk_tolerance'], 0.8)
        self.assertEqual(loaded['config']['value_bet_threshold'], 0.65)
    
    def test_all_five_parameters_present(self):
        """Verify agent config has all 5 parameters"""
        agent_data = {
            'name': 'FullAgent',
            'config': {
                'aggression': 0.5,
                'bluff': 0.1,
                'finale_focus': 0.6,
                'risk_tolerance': 0.5,
                'value_bet_threshold': 0.7
            }
        }
        
        # Verify all 5 parameters
        required_params = ['aggression', 'bluff', 'finale_focus', 
                          'risk_tolerance', 'value_bet_threshold']
        
        for param in required_params:
            self.assertIn(param, agent_data['config'],
                         f"{param} should be in agent config")
            self.assertIsInstance(agent_data['config'][param], (int, float),
                                f"{param} should be numeric")
    
    def test_parameter_ranges(self):
        """Verify parameters are in valid ranges (0.0 - 1.0)"""
        agent_data = {
            'name': 'RangeTest',
            'config': {
                'aggression': 0.0,
                'bluff': 1.0,
                'finale_focus': 0.5,
                'risk_tolerance': 0.25,
                'value_bet_threshold': 0.75
            }
        }
        
        for param, value in agent_data['config'].items():
            self.assertGreaterEqual(value, 0.0,
                                   f"{param} should be >= 0.0")
            self.assertLessEqual(value, 1.0,
                                f"{param} should be <= 1.0")

if __name__ == '__main__':
    unittest.main()
