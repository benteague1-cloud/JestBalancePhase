import unittest
from src.jest.game_session import GameSession
from src.core.definitions import Joker

class TestJokerDeckValidation(unittest.TestCase):
    def test_joker_deck_actually_applied(self):
        """Test that the selected joker deck is actually used in the game (Issue #7 - Phase 3.1)"""
        
        # Create a custom joker deck list with a unique joker
        # We'll use "The Jester" repeated 5 times to be sure
        # Note: GameSession expects a list of Joker objects, not dicts
        custom_joker_list = [Joker("The Jester", "Wildcard", "wildcard") for _ in range(5)]
        
        # Initialize session with this custom deck
        session = GameSession(num_decks=2, joker_deck_list=custom_joker_list, seed=42)
        
        player_config = [
            {'name': 'Alice', 'type': 'Random'},
            {'name': 'Bob', 'type': 'Random'}
        ]
        
        # We need to hook into the game execution to check the joker deck
        # We can do this by inspecting the session.joker_shoe AFTER the first hand starts
        # But run_hand creates the game instance internally.
        
        # Let's run the game for 1 hand only to initialize everything
        # We can mock run_finale to avoid full game completion if needed, 
        # but start_game runs all 5 hands.
        
        # Alternative: We can manually call run_hand like the tests in test_game_session_persistence.py used to
        # But run_hand requires setup.
        
        # Run just one hand to initialize the game and joker shoe
        # This is much faster than start_game which runs 5 hands + finale
        player_names = [p['name'] for p in player_config]
        # session.start_game(player_config) # REMOVED to avoid loop
        # Wait, start_game runs the loop.
        # Let's manually init what start_game does, then run 1 hand.
        
        session.player_collections = {name: [] for name in player_names}
        session.player_hand_vp = {name: 0 for name in player_names}
        session.agents = {}
        for p_conf in player_config:
            session.agents[p_conf['name']] = None # We don't need actual agents for this test
            
        # Run hand 1
        session.run_hand(1, player_names)
        
        # Now check session.joker_shoe
        self.assertIsNotNone(session.joker_shoe, "Joker shoe should be captured")
        
        # Verify the contents of the joker shoe
        # It should ONLY contain "The Jester"
        
        # The shoe might be partially dealt, so we check remaining cards + dealt cards?
        # Or just check that every card we find is "The Jester"
        
        # Check remaining cards in shoe
        for card in session.joker_shoe.cards:
            self.assertEqual(card.name, "The Jester", "All jokers in shoe should be 'The Jester'")
            
        # Also check that we have roughly the right number (minus dealt ones)
        # 5 total. 5 hands * (1 hole * 2 players + 3 community) = 25 jokers needed?
        # Wait, if we only provide 5 jokers, the deck will run out.
        # But the test is just to verify the TYPE of jokers.
        
        # If the default deck was used, we would see "The Joker", "The Queen", etc.
        # So checking that ALL cards are "The Jester" is sufficient proof.
        
        print(f"\nVerified Joker Shoe contains {len(session.joker_shoe.cards)} 'The Jester' cards.")

if __name__ == '__main__':
    unittest.main()
