import pytest
from src.core.game_logic import TexasHoldemGame
from src.core.definitions import Card, Joker

class TestNegatingJokers:
    
    @pytest.fixture
    def game(self):
        return TexasHoldemGame(num_decks=1)

    def test_community_negation_affects_all(self, game):
        """Verify that a community negating joker affects all players."""
        # Setup: Community has "Pair_negated"
        pair_negated = Joker(
            name="Pair_negated",
            nl_effect="Negates Pair",
            effect_type="global_rule_change",
            effect_params={'rule': 'negate_hand', 'hand_type': 'Pair'}
        )
        game.community_jokers = [pair_negated]
        
        # Player 1 has a Pair
        game.add_player("P1")
        p1 = game.players[0]
        p1.hand = [Card("King", "Hearts"), Card("King", "Spades")]
        game.community_cards = [Card("2", "Clubs"), Card("3", "Diamonds"), Card("4", "Hearts"), Card("5", "Spades"), Card("9", "Clubs")]
        
        # Player 2 has a Pair
        game.add_player("P2")
        p2 = game.players[1]
        p2.hand = [Card("Queen", "Hearts"), Card("Queen", "Spades")]
        
        # Evaluate
        results = game.evaluate_all_players()
        
        # Both should be downgraded to High Card (or whatever is best, likely High Card here)
        for res in results:
            assert res[1] != "Pair", f"Player {res[0]} should not have a Pair"
            assert res[1] == "High Card", f"Player {res[0]} should have High Card"

    def test_immunity_logic(self, game):
        """Verify that a player holding the negating joker is immune, but others are not."""
        # Setup: Player 1 holds "Pair_negated"
        pair_negated = Joker(
            name="Pair_negated",
            nl_effect="Negates Pair",
            effect_type="global_rule_change",
            effect_params={'rule': 'negate_hand', 'hand_type': 'Pair'}
        )
        
        game.add_player("ImmunePlayer")
        p1 = game.players[0]
        p1.hole_joker = pair_negated
        p1.hand = [Card("King", "Hearts"), Card("King", "Spades")]
        
        game.add_player("VictimPlayer")
        p2 = game.players[1]
        p2.hole_joker = None
        p2.hand = [Card("Queen", "Hearts"), Card("Queen", "Spades")]
        
        game.community_cards = [Card("2", "Clubs"), Card("3", "Diamonds"), Card("4", "Hearts"), Card("5", "Spades"), Card("9", "Clubs")]
        
        # Evaluate
        results = game.evaluate_all_players()
        
        # Find results by name
        res_p1 = next(r for r in results if r[0] == "ImmunePlayer")
        res_p2 = next(r for r in results if r[0] == "VictimPlayer")
        
        # P1 should have Pair (Immune)
        assert res_p1[1] == "Pair", "ImmunePlayer should still have a Pair"
        
        # P2 should NOT have Pair (Victim)
        assert res_p2[1] != "Pair", "VictimPlayer should not have a Pair"
        assert res_p2[1] == "High Card", "VictimPlayer should have High Card"

    def test_cross_negation(self, game):
        """Verify that multiple players holding different negating jokers affect each other."""
        # P1 holds "Pair_negated" -> Immune to Pair negation, causes Pair negation for others
        # P2 holds "Flush_negated" -> Immune to Flush negation, causes Flush negation for others
        
        pair_negated = Joker(name="Pair_negated", nl_effect="Negates Pair", effect_type="global_rule_change", effect_params={'rule': 'negate_hand', 'hand_type': 'Pair'})
        flush_negated = Joker(name="Flush_negated", nl_effect="Negates Flush", effect_type="global_rule_change", effect_params={'rule': 'negate_hand', 'hand_type': 'Flush'})
        
        game.add_player("P1")
        p1 = game.players[0]
        p1.hole_joker = pair_negated
        # P1 has a Flush (should be negated by P2) AND a Pair (should be allowed by immunity)
        # Let's give P1 a Flush that also contains a Pair? Or just check one at a time.
        # Let's give P1 a Flush. P2's joker should negate it.
        p1.hand = [Card("2", "Hearts"), Card("3", "Hearts")]
        
        game.add_player("P2")
        p2 = game.players[1]
        p2.hole_joker = flush_negated
        # P2 has a Pair. P1's joker should negate it.
        p2.hand = [Card("King", "Clubs"), Card("King", "Spades")]
        
        # Community: Hearts for Flush, junk for others
        game.community_cards = [Card("4", "Hearts"), Card("5", "Hearts"), Card("6", "Hearts"), Card("9", "Diamonds"), Card("10", "Spades")]
        
        # Evaluate
        results = game.evaluate_all_players()
        res_p1 = next(r for r in results if r[0] == "P1")
        res_p2 = next(r for r in results if r[0] == "P2")
        
        # P1 has a Flush in cards, but P2 negates it. P1 should NOT have Flush.
        # P1 also has a Straight Flush possibility? 2,3,4,5,6 is a Straight Flush.
        # Wait, 2,3,4,5,6 Hearts is a Straight Flush. "Flush_negated" only negates "Flush".
        # Does it negate Straight Flush? The implementation checks exact string match.
        # So "Flush" negation does NOT negate "Straight Flush".
        # Let's break the Straight Flush to be sure.
        # Change community to be non-consecutive hearts.
        
        # Re-setup for clarity
        game.community_cards = [Card("2", "Hearts"), Card("4", "Hearts"), Card("6", "Hearts"), Card("9", "Diamonds"), Card("10", "Spades")]
        p1.hand = [Card("8", "Hearts"), Card("King", "Hearts")] # Flush
        p2.hand = [Card("Queen", "Clubs"), Card("Queen", "Diamonds")] # Pair
        
        results = game.evaluate_all_players()
        res_p1 = next(r for r in results if r[0] == "P1")
        res_p2 = next(r for r in results if r[0] == "P2")
        
        assert res_p1[1] != "Flush", "P1's Flush should be negated by P2"
        assert res_p2[1] != "Pair", "P2's Pair should be negated by P1"

    def test_heterophobia_immunity(self, game):
        """Verify Heterophobia also respects immunity."""
        heterophobia = Joker(
            name="Heterophobia",
            nl_effect="Negates Straight",
            effect_type="global_rule_change",
            effect_params={'rule': 'negate_hand', 'hand_type': 'Straight'}
        )
        
        game.add_player("Immune")
        p1 = game.players[0]
        p1.hole_joker = heterophobia
        p1.hand = [Card("2", "Clubs"), Card("3", "Diamonds")]
        
        game.add_player("Victim")
        p2 = game.players[1]
        p2.hole_joker = None
        p2.hand = [Card("2", "Spades"), Card("3", "Hearts")]
        
        game.community_cards = [Card("4", "Clubs"), Card("5", "Diamonds"), Card("6", "Hearts"), Card("9", "Clubs"), Card("10", "Spades")]
        
        results = game.evaluate_all_players()
        res_p1 = next(r for r in results if r[0] == "Immune")
        res_p2 = next(r for r in results if r[0] == "Victim")
        
        assert res_p1[1] == "Straight", "Immune player should have Straight"
        assert res_p2[1] != "Straight", "Victim player should not have Straight"
