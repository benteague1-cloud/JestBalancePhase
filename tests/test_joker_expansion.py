import unittest
from src.core.definitions import Card, Joker
from src.core.game_components import JokerDeck
from src.core.game_logic import TexasHoldemGame
from src.core.master_joker_deck import THE_JOKER_DECK

class TestJokerExpansion(unittest.TestCase):
    def setUp(self):
        self.game = TexasHoldemGame()

    def test_high_up_boosts_high_card(self):
        # Joker: "High-up" (Target: "High Card", Modifier: +2.0)
        high_up = Joker("High-up", "Boosts High Card", "boost", {'target_hand': 'High Card', 'modifier': 2.0})
        self.game.joker_deck = JokerDeck([high_up])
        
        self.game.add_player("Alice")
        # Give Alice a High Card hand
        self.game.deck.cards = [
            Card("2", "Hearts"), Card("3", "Clubs"), Card("5", "Diamonds"), Card("7", "Spades"), Card("9", "Hearts"), # Community
            Card("Jack", "Clubs"), Card("King", "Diamonds") # Hole
        ]
        # King High
        
        self.game.play_full_hand()
        # Force the joker to be the hole joker for Alice
        self.game.players[0].hole_joker = high_up
        self.game.community_jokers = []
        
        results = self.game.evaluate_all_players()
        # results[0] is Alice. results[0][2] is rank.
        # Base High Card rank is 2.0. With boost it should be 4.0.
        self.assertEqual(results[0][2], 4.0)
        self.assertEqual(results[0][1], "High Card")

    def test_flush_up_boosts_standard_flush(self):
        # Joker: "Flush-up" (Target: ['Flush', '4-Card Flush'], Modifier: +2.0)
        # Note: We are testing the list-based target here, which requires the code change.
        flush_up = Joker("Flush-up", "Boosts Flush", "boost", {'target_hand': ['Flush', '4-Card Flush'], 'modifier': 2.0})
        self.game.joker_deck = JokerDeck([flush_up])
        
        self.game.add_player("Bob")
        # Give Bob a Flush
        self.game.deck.cards = [
            Card("2", "Hearts"), Card("3", "Hearts"), Card("5", "Hearts"), Card("7", "Hearts"), Card("9", "Hearts"), # Community
            Card("Jack", "Clubs"), Card("King", "Diamonds") # Hole
        ]
        
        self.game.play_full_hand()
        self.game.players[0].hole_joker = flush_up
        self.game.community_jokers = []
        
        results = self.game.evaluate_all_players()
        # Base Flush rank is 7.0. With boost it should be 9.0.
        self.assertEqual(results[0][2], 9.0)
        self.assertEqual(results[0][1], "Flush")

    def test_flush_up_boosts_4_card_flush(self):
        # Joker: "Flush-up" (Target: ['Flush', '4-Card Flush'], Modifier: +2.0)
        # We also need "Four Fingered Freddy" to unlock 4-card hands.
        flush_up = Joker("Flush-up", "Boosts Flush", "boost", {'target_hand': ['Flush', '4-Card Flush'], 'modifier': 2.0})
        freddy = Joker("Freddy", "Unlocks 4-card hands", "player_rule_change", {'rule': 'allow_4_card_hand'})
        
        self.game.joker_deck = JokerDeck([flush_up, freddy])
        
        self.game.add_player("Charlie")
        # Give Charlie a 4-Card Flush (and no 5-card hand better than High Card/Pair)
        self.game.deck.cards = [
            Card("2", "Hearts"), Card("3", "Hearts"), Card("5", "Hearts"), Card("7", "Hearts"), # 4 Hearts
            Card("9", "Clubs"), Card("Jack", "Diamonds"), Card("King", "Spades") # Trash
        ]
        
        self.game.play_full_hand()
        # Charlie gets both jokers (one hole, one community, or we just force them)
        self.game.players[0].hole_joker = flush_up
        self.game.community_jokers = [freddy]
        
        results = self.game.evaluate_all_players()
        # Base 4-Card Flush rank is 6.5. With boost it should be 8.5.
        self.assertEqual(results[0][2], 8.5)
        self.assertEqual(results[0][1], "4-Card Flush")

    def test_straight_up_boosts_4_card_straight(self):
        # Joker: "Straight-up" (Target: ['Straight', '4-Card Straight'], Modifier: +2.0)
        straight_up = Joker("Straight-up", "Boosts Straight", "boost", {'target_hand': ['Straight', '4-Card Straight'], 'modifier': 2.0})
        freddy = Joker("Freddy", "Unlocks 4-card hands", "player_rule_change", {'rule': 'allow_4_card_hand'})
        
        self.game.joker_deck = JokerDeck([straight_up, freddy])
        
        self.game.add_player("Dave")
        # Give Dave a 4-Card Straight (2, 3, 4, 5)
        self.game.deck.cards = [
            Card("2", "Hearts"), Card("3", "Clubs"), Card("4", "Diamonds"), Card("5", "Spades"), # Straight
            Card("9", "Clubs"), Card("Jack", "Diamonds"), Card("King", "Spades") # Trash
        ]
        
        self.game.play_full_hand()
        self.game.players[0].hole_joker = straight_up
        self.game.community_jokers = [freddy]
        
        results = self.game.evaluate_all_players()
        # Base 4-Card Straight rank is 5.5. With boost it should be 7.5.
        self.assertEqual(results[0][2], 7.5)
        self.assertEqual(results[0][1], "4-Card Straight")

    def test_bouquet_up_boosts_bouquet(self):
        # Joker: "Bouquet-up" (Target: ['Bouquet A', ...], Modifier: +2.0)
        bouquet_up = Joker("Bouquet-up", "Boosts Bouquet", "boost", {'target_hand': ['Bouquet A', 'Bouquet B', 'Bouquet C', 'Bouquet D'], 'modifier': 2.0})
        # We need "The Bouquet" to unlock the hand type
        the_bouquet = Joker("The Bouquet", "Unlocks Bouquet", "player_rule_change", {'rule': 'allow_bouquet'})
        
        self.game.joker_deck = JokerDeck([bouquet_up, the_bouquet])
        
        self.game.add_player("Eve")
        # Give Eve a Bouquet A (4 suits, 1 Face/Ace)
        # Ace of Spades, 2 of Hearts, 3 of Clubs, 4 of Diamonds
        self.game.deck.cards = [
            Card("Ace", "Spades"), Card("2", "Hearts"), Card("3", "Clubs"), Card("4", "Diamonds"), # Bouquet A
            Card("9", "Clubs"), Card("Jack", "Diamonds"), Card("King", "Spades") # Trash
        ]
        
        self.game.play_full_hand()
        self.game.players[0].hole_joker = bouquet_up
        self.game.community_jokers = [the_bouquet]
        
        results = self.game.evaluate_all_players()
        # Base Bouquet B rank is 5.4 (found better hand than A). With boost it should be 7.4.
        self.assertEqual(results[0][2], 7.4)
        self.assertIn("Bouquet", results[0][1])

if __name__ == '__main__':
    unittest.main()
