import unittest
import os
import json
from unittest.mock import patch, MagicMock
# We will import the module to be tested. 
# Note: We haven't created it yet, so this import will fail initially (RED).
# We assume the script will be importable (i.e., functions are defined, main execution is guarded).
import src.utils.manage_joker_decks as manage_joker_decks

class TestManageJokerDecks(unittest.TestCase):
    def setUp(self):
        self.test_dir = "tests/temp_configs"
        if not os.path.exists(self.test_dir):
            os.makedirs(self.test_dir)
        
        # Create a dummy config
        with open(os.path.join(self.test_dir, "test_deck.json"), 'w') as f:
            json.dump({"WildFyre": 1}, f)

    def tearDown(self):
        # Clean up
        for f in os.listdir(self.test_dir):
            os.remove(os.path.join(self.test_dir, f))
        os.rmdir(self.test_dir)

    @patch('src.utils.manage_joker_decks.CONFIG_DIR', new="tests/temp_configs")
    def test_list_decks(self):
        decks = manage_joker_decks.list_decks()
        self.assertIn("test_deck.json", decks)

    @patch('src.utils.manage_joker_decks.CONFIG_DIR', new="tests/temp_configs")
    def test_validate_deck_valid(self):
        # Should return True for a valid deck
        is_valid, msg = manage_joker_decks.validate_deck("test_deck.json")
        self.assertTrue(is_valid)

    @patch('src.utils.manage_joker_decks.CONFIG_DIR', new="tests/temp_configs")
    def test_validate_deck_invalid(self):
        # Create invalid file
        with open(os.path.join(self.test_dir, "bad.json"), 'w') as f:
            json.dump({"FakeJoker": 1}, f)
            
        is_valid, msg = manage_joker_decks.validate_deck("bad.json")
        self.assertFalse(is_valid)
        self.assertIn("Unknown joker name", msg)

if __name__ == '__main__':
    unittest.main()
