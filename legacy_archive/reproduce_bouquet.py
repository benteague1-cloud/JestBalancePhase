
from game_logic import TexasHoldemGame
from definitions import Card, Joker
from game_components import Player

def test_bouquet_logic():
    print("--- Starting Bouquet Logic Test ---")
    
    # 1. Setup Game
    game = TexasHoldemGame(num_decks=1)
    game.add_player("Test Player")
    player = game.players[0]
    
    # 2. Give Player a Bouquet Hand (Bouquet B: 2 Face Cards)
    # Needs 4 different suits and at least 1 face card (Jack+)
    # Let's give: Ace of Spades, King of Hearts, 5 of Diamonds, 2 of Clubs
    # This has 2 Face/Ace cards (Ace, King) -> Tier 2 -> Bouquet B
    player.hand = [
        Card("Ace", "Spades"),
        Card("King", "Hearts")
    ]
    game.community_cards = [
        Card("5", "Diamonds"),
        Card("2", "Clubs")
        # Total 4 cards: A(S), K(H), 5(D), 2(C) -> Bouquet B only
    ]
    
    # 3. Give Player "The Bouquet" Joker to unlock it
    bouquet_joker = Joker(
        name="The Bouquet",
        nl_effect="Unlocks the 4-card 'Bouquet' hand type (4 different suits, min 1 face/ace).",
        effect_type="player_rule_change",
        effect_params={'rule': 'allow_bouquet'}
    )
    player.hole_joker = bouquet_joker
    
    # 4. Evaluate
    results = game.evaluate_all_players()
    best_hand = results[0] # (name, type, rank, primary, kickers, suits)
    
    # best_hand is (name, hand_type, hand_rank, ...)
    print(f"Best Hand: {best_hand[1]}")
    print(f"Rank: {best_hand[2]}")
    
    if best_hand[2] == 7.2:
        print("SUCCESS: Bouquet B is Rank 7.2")
    else:
        print(f"FAILURE: Expected 7.2, got {best_hand[2]}")

if __name__ == "__main__":
    test_bouquet_logic()
