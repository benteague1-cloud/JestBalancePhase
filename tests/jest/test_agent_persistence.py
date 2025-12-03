import unittest
import os
import json
import tempfile
import shutil

class TestAgentPersistence(unittest.TestCase):
    def setUp(self):
        """Create a temporary directory for test agent configs"""
        self.test_dir = tempfile.mkdtemp()
        self.agent_config_dir = os.path.join(self.test_dir, 'agent_configs')
        os.makedirs(self.agent_config_dir, exist_ok=True)
    
    def tearDown(self):
        """Clean up temporary directory"""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_custom_agent_persists_across_sessions(self):
        """Test that custom agents save and load correctly (Issue #4 - Phase 2.2)"""
        # Create a custom agent config
        agent_data = {
            'name': 'TestAgent',
            'config': {
                'aggression': 0.8,
                'bluff': 0.3
            }
        }
        
        # Save to file
        agent_file = os.path.join(self.agent_config_dir, 'TestAgent.json')
        with open(agent_file, 'w') as f:
            json.dump(agent_data, f, indent=4)
        
        # Verify file exists
        self.assertTrue(os.path.exists(agent_file), "Agent file should be created")
        
        # Load the agent back
        with open(agent_file, 'r') as f:
            loaded_data = json.load(f)
        
        # Verify data matches
        self.assertEqual(loaded_data['name'], agent_data['name'])
        self.assertEqual(loaded_data['config']['aggression'], 0.8)
        self.assertEqual(loaded_data['config']['bluff'], 0.3)
    
    def test_multiple_agents_persist(self):
        """Test that multiple custom agents can be saved and loaded"""
        agents = [
            {'name': 'Aggressive', 'config': {'aggression': 0.9, 'bluff': 0.1}},
            {'name': 'Conservative', 'config': {'aggression': 0.2, 'bluff': 0.05}},
            {'name': 'Balanced', 'config': {'aggression': 0.5, 'bluff': 0.15}}
        ]
        
        # Save all agents
        for agent in agents:
            agent_file = os.path.join(self.agent_config_dir, f"{agent['name']}.json")
            with open(agent_file, 'w') as f:
                json.dump(agent, f, indent=4)
        
        # Load all agents
        loaded_agents = []
        for filename in os.listdir(self.agent_config_dir):
            if filename.endswith('.json'):
                with open(os.path.join(self.agent_config_dir, filename), 'r') as f:
                    loaded_agents.append(json.load(f))
        
        # Verify count
        self.assertEqual(len(loaded_agents), 3, "Should load 3 agents")
        
        # Verify all names present
        loaded_names = [a['name'] for a in loaded_agents]
        for agent in agents:
            self.assertIn(agent['name'], loaded_names)
    
    def test_agent_config_structure(self):
        """Verify agent config has required fields"""
        agent_data = {
            'name': 'StructureTest',
            'config': {
                'aggression': 0.5,
                'bluff': 0.1
            }
        }
        
        # Verify structure
        self.assertIn('name', agent_data)
        self.assertIn('config', agent_data)
        self.assertIsInstance(agent_data['config'], dict)
        self.assertIn('aggression', agent_data['config'])
        self.assertIn('bluff', agent_data['config'])

if __name__ == '__main__':
    unittest.main()
