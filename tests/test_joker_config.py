import unittest
import os
import json
from src.config.joker_config_manager import load_joker_deck_from_json, save_joker_deck_to_json, get_available_jokers
from src.core.definitions import Joker
from src.core.game_logic import TexasHoldemGame

class TestJokerConfigManager(unittest.TestCase):
    def setUp(self):
        self.test_config_path = "tests/temp_test_config.json"
        self.test_data = {
            "WildFyre": 2,
            "7 is Heaven": 5
        }

    def tearDown(self):
        if os.path.exists(self.test_config_path):
            os.remove(self.test_config_path)

    def test_get_available_jokers(self):
        jokers = get_available_jokers()
        self.assertIn("WildFyre", jokers)
        self.assertIn("Heterophobia", jokers)
        self.assertTrue(len(jokers) > 0)

    def test_save_and_load_config(self):
        # Save
        save_joker_deck_to_json("Test Deck", self.test_data, self.test_config_path)
        
        # Verify file exists
        self.assertTrue(os.path.exists(self.test_config_path))
        
        # Load
        deck = load_joker_deck_from_json(self.test_config_path)
        
        # Verify deck content
        # 2 WildFyre + 5 7 is Heaven = 7 cards
        self.assertEqual(len(deck), 7)
        
        wildfyres = [c for c in deck if c.name == "WildFyre"]
        self.assertEqual(len(wildfyres), 2)
        
        sevens = [c for c in deck if c.name == "7 is Heaven"]
        self.assertEqual(len(sevens), 5)

    def test_load_invalid_joker(self):
        invalid_data = {"FakeJoker": 1}
        with open(self.test_config_path, 'w') as f:
            json.dump(invalid_data, f)
            
        with self.assertRaises(ValueError):
            load_joker_deck_from_json(self.test_config_path)

    def test_game_integration(self):
        # Create a custom deck list
        # We need actual Joker objects, so we load them or create them
        # Since we can't easily create valid Joker objects that match master_joker_deck exactly without importing,
        # we'll use the config manager to load a temporary config.
        
        temp_config = {"WildFyre": 5}
        save_joker_deck_to_json("Temp", temp_config, self.test_config_path)
        custom_deck = load_joker_deck_from_json(self.test_config_path)
        
        # Initialize game with custom deck
        game = TexasHoldemGame(joker_deck_list=custom_deck)
        
        # Verify game uses this deck
        self.assertEqual(len(game.joker_deck.cards), 5)
        self.assertEqual(game.joker_deck.cards[0].name, "WildFyre")

if __name__ == '__main__':
    unittest.main()
