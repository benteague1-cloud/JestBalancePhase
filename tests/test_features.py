import unittest
from src.core.definitions import Card, Joker
from src.core.game_components import JokerDeck
from src.core.game_logic import TexasHoldemGame
from src.core.master_joker_deck import THE_JOKER_DECK

def find_joker_by_name(deck, name):
    """Finds the first joker with a matching name from the deck."""
    for joker in deck:
        if joker.name == name:
            return joker
    return None

class TestHandPromotion(unittest.TestCase):
    def setUp(self):
        self.promotion_joker = Joker("The Seven's Sin", "Three 7s becomes Sevens High", "hand_promotion", 
                                     {'target_rank': '7', 'required_count': 3, 'promoted_rank': 8.5, 'promoted_name': 'Sevens High'})
        self.joker_set = [self.promotion_joker]
        
        self.game = TexasHoldemGame()
        self.game.joker_deck = JokerDeck(self.joker_set)
        
        self.game.add_player("Alice")
        self.game.add_player("Bob")

    def test_hand_promotion_is_successful(self):
        alice = self.game.players[0]
        alice.hand = [Card("7", "Hearts"), Card("7", "Diamonds")]
        alice.hole_joker = self.promotion_joker
        bob = self.game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        self.game.community_cards = [Card("7", "Clubs"), Card("King", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds"), Card("4", "Spades")]
        winner_name, _, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's hand should be promoted and win.")
    
    def test_hand_promotion_is_not_met(self):
        alice = self.game.players[0]
        alice.hand = [Card("6", "Hearts"), Card("6", "Diamonds")]
        alice.hole_joker = self.promotion_joker
        bob = self.game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King","Diamonds")]
        self.game.community_cards = [Card("6", "Clubs"), Card("King", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds"), Card("4", "Spades")]
        winner_name, _, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob", "Bob should win as Alice's hand does not meet promotion criteria.")

    def test_hand_promotion_also_updates_hand_type_string(self):
        alice = self.game.players[0]
        alice.hand = [Card("7", "Hearts"), Card("7", "Diamonds")]
        alice.hole_joker = self.promotion_joker
        bob = self.game.players[1]
        bob.hand = [Card("2", "Hearts"), Card("3", "Diamonds")] 
        self.game.community_cards = [Card("7", "Clubs"), Card("King", "Spades"), Card("5", "Clubs"), Card("9", "Diamonds"), Card("4", "Spades")]
        winner_name, winner_hand_type, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice")
        self.assertEqual(winner_hand_type, "Sevens High", "The winner's hand type should be the new promoted name.")

class TestBouquetHand(unittest.TestCase):
    def setUp(self):
        self.bouquet_joker = find_joker_by_name(THE_JOKER_DECK, "The Bouquet")
        self.assertIsNotNone(
            self.bouquet_joker, 
            "FAIL: The 'TestBouquetHand' test class could not find 'The Bouquet' joker in THE_JOKER_DECK."
        )
        self.game = TexasHoldemGame()
        self.game.joker_deck = JokerDeck([self.bouquet_joker])

        self.game.add_player("Alice")
        self.game.add_player("Bob")

    def test_bouquet_hand_beats_standard_hand(self):
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Spades")]
        alice.hole_joker = self.bouquet_joker 
        bob = self.game.players[1]
        bob.hand = [Card("10", "Hearts"), Card("10", "Diamonds")] 
        self.game.community_cards = [
            Card("Queen", "Diamonds"), Card("5", "Clubs"), Card("10", "Clubs"),
            Card("2", "Hearts"), Card("8", "Spades")
        ]
        winner_name, winner_hand_type, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's Bouquet (Rank 5.6) should beat Bob's Trips (Rank 5)")
        self.assertEqual(winner_hand_type, "Bouquet C")

    def test_bouquet_joker_is_required(self):
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Spades")] 
        bob = self.game.players[1]
        bob.hand = [Card("10", "Hearts"), Card("10", "Diamonds")] 
        self.game.community_cards = [
            Card("Queen", "Diamonds"), Card("5", "Clubs"), Card("10", "Clubs"),
            Card("2", "Hearts"), Card("8", "Spades")
        ]
        self.game.community_jokers = [] 
        winner_name, _, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob", "Bob's Trips (Rank 5) should beat Alice's High Card (Rank 2)")

    def test_bouquet_tier_ranking(self):
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Spades")]
        alice.hole_joker = self.bouquet_joker
        
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Diamonds"), Card("King", "Clubs")] 
        
        self.game.community_cards = [
            Card("Queen", "Diamonds"),
            Card("5", "Clubs"),
            Card("7", "Spades"),
            Card("2", "Hearts"),
            Card("8", "Hearts")
        ]
        winner_name, _, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's Bouquet C (Rank 5.6) should beat Bob's Bouquet B (Rank 5.4)")

    def test_bouquet_rank_tiebreaker(self):
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Spades")]
        alice.hole_joker = self.bouquet_joker
        
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Diamonds"), Card("King", "Clubs")] 
        
        self.game.community_cards = [
            Card("Queen", "Diamonds"), Card("5", "Clubs"), Card("Jack", "Spades"),
            Card("8", "Hearts"), Card("2", "Spades")
        ]
        winner_name, _, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's Bouquet (A,K,Q) should beat Bob's (A,K,J) on rank tie-break")

    def test_bouquet_5th_card_kicker_tiebreaker(self):
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("10", "Spades")]
        alice.hole_joker = self.bouquet_joker
        
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Diamonds"), Card("9", "Clubs")]
        
        self.game.community_cards = [
            Card("King", "Spades"), Card("Queen", "Clubs"), Card("5", "Diamonds"),
            Card("2", "Hearts"), Card("3", "Spades")
        ]
        winner_name, _, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win on the 5th card kicker (10 vs 9)")

    def test_bouquet_joker_is_player_specific(self):
        bouquet_joker = find_joker_by_name(THE_JOKER_DECK, "The Bouquet")
        self.assertIsNotNone(bouquet_joker)

        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([bouquet_joker])
        
        game.add_player("Alice")
        game.add_player("Bob")
        
        alice = game.players[0]
        alice.hand = [Card("Jack", "Hearts"), Card("10", "Diamonds")]
        alice.hole_joker = bouquet_joker
        
        bob = game.players[1] 
        bob.hand = [Card("Ace", "Clubs"), Card("King", "Spades")] 
        
        game.community_cards = [
            Card("5", "Clubs"), Card("2", "Spades"),
            Card("Queen", "Hearts"), Card("8", "Diamonds"),
            Card("3", "Hearts")
        ]
        
        winner_name, hand_type, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "FAIL: Alice should win because Bob's Bouquet hand should not be unlocked.")
        self.assertEqual(hand_type, "Bouquet A")

class TestFourCardHand(unittest.TestCase):
    def setUp(self):
        self.freddy_joker = find_joker_by_name(THE_JOKER_DECK, "Four Fingered Freddy")
        self.assertIsNotNone(
            self.freddy_joker, 
            "FAIL: The 'TestFourCardHand' test class could not find 'Four Fingered Freddy' in THE_JOKER_DECK."
        )
        
        self.game = TexasHoldemGame()
        self.game.joker_deck = JokerDeck([self.freddy_joker])

        self.game.add_player("Alice")
        self.game.add_player("Bob")

    def test_4_card_flush_beats_5_card_straight(self):
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] 
        alice.hole_joker = self.freddy_joker
        
        bob = self.game.players[1]
        bob.hand = [Card("10", "Diamonds"), Card("9", "Clubs")] 
        
        self.game.community_cards = [
            Card("Jack", "Hearts"), Card("5", "Hearts"),
            Card("8", "Spades"), Card("7", "Clubs"), Card("6", "Diamonds")
        ]
        
        winner_name, winner_hand_type, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice")
        self.assertEqual(winner_hand_type, "4-Card Flush")

    def test_5_card_flush_beats_4_card_flush(self):
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] 
        alice.hole_joker = self.freddy_joker
        
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Spades"), Card("King", "Spades")] 
        
        self.game.community_cards = [
            Card("Jack", "Hearts"), Card("5", "Hearts"),
            Card("Jack", "Spades"), Card("5", "Spades"), Card("2", "Spades")
        ]
        
        winner_name, winner_hand_type, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob")
        self.assertEqual(winner_hand_type, "Flush")

    def test_4_card_straight_flush_is_highest(self):
        alice = self.game.players[0]
        alice.hand = [Card("10", "Diamonds"), Card("9", "Diamonds")] 
        alice.hole_joker = self.freddy_joker
        
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Spades"), Card("Ace", "Clubs")] 
        
        self.game.community_cards = [
            Card("8", "Diamonds"), Card("7", "Diamonds"),
            Card("Ace", "Hearts"), Card("King", "Spades"), Card("King", "Clubs")
        ]
        
        winner_name, winner_hand_type, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice")
        self.assertEqual(winner_hand_type, "4-Card Straight Flush")

    def test_joker_is_required_for_4_card_hand(self):
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] 
        
        bob = self.game.players[1]
        bob.hand = [Card("10", "Diamonds"), Card("9", "Clubs")] 
        
        self.game.community_cards = [
            Card("Jack", "Hearts"), Card("5", "Hearts"),
            Card("8", "Spades"), Card("7", "Clubs"), Card("6", "Diamonds")
        ]
        
        winner_name, winner_hand_type, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob")
        self.assertEqual(winner_hand_type, "Straight")

if __name__ == "__main__":
    unittest.main()
