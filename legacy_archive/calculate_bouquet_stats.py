
import random
import sys
from collections import defaultdict
from game_logic import TexasHoldemGame
from definitions import Card, Joker
from game_components import JokerDeck

def run_simulation(mode, num_simulations=10000):
    print(f"\n--- Starting Simulation: {mode} ({num_simulations} hands) ---")
    
    # Setup Game
    game = TexasHoldemGame(num_decks=1)
    game.add_player("Sim Player")
    player = game.players[0]
    
    # Setup Joker Deck based on mode
    bouquet_joker_def = {
        "name": "The Bouquet",
        "effect_type": "player_rule_change",
        "effect_params": {"rule": "allow_bouquet"},
        "nl_effect": "Unlocks Bouquet"
    }
    
    # We need to construct a list of Joker objects for the deck
    # We'll create a custom list to pass to the game if needed, 
    # but TexasHoldemGame expects a list of dictionaries for the JokerDeck constructor 
    # OR we can manually manipulate the deck after creation.
    
    # Manually override the joker deck for precision
    custom_deck = []
    
    if mode == "2 Jokers":
        # 2 Bouquets, 52 others (Standard size is usually 54)
        for _ in range(2):
            custom_deck.append(Joker(**bouquet_joker_def))
        for i in range(52):
            custom_deck.append(Joker(name=f"Filler {i}", effect_type="none", nl_effect="None", effect_params={}))
    elif mode == "4 Jokers":
        # 4 Bouquets, 50 others
        for _ in range(4):
            custom_deck.append(Joker(**bouquet_joker_def))
        for i in range(50):
            custom_deck.append(Joker(name=f"Filler {i}", effect_type="none", nl_effect="None", effect_params={}))
    elif mode == "Always Unlocked":
        # Deck doesn't matter, we will force the unlock
        pass
        
    if mode != "Always Unlocked":
        # IMPORTANT: Update original_cards so reset() works correctly
        game.joker_deck.cards = list(custom_deck)
        game.joker_deck.original_cards = list(custom_deck)
        game.joker_deck.shuffle()

    stats = defaultdict(int)
    bouquet_stats = defaultdict(int)
    
    for i in range(num_simulations):
        if i % 1000 == 0:
            # Print to stderr so it shows up even if stdout is redirected
            print(f"Simulating hand {i}/{num_simulations} ({(i/num_simulations)*100:.1f}%)", file=sys.stderr)
        
        # Reset every 5 hands to optimize performance (5 hands * ~7 cards < 52)
        if i % 5 == 0:
            game.reset_deck()
            
        game.start_new_hand()
        game.deal_flop()
        game.deal_turn()
        game.deal_river()
        
        # Force unlock if mode is "Always Unlocked"
        if mode == "Always Unlocked":
            # We can force this by giving the player a temporary hole joker just for evaluation
            # OR by patching the evaluation context. 
            # Easiest is to give the player the joker.
            player.hole_joker = Joker(**bouquet_joker_def)
            
        # Evaluate
        results = game.evaluate_all_players()
        hand_type = results[0][1]
        
        stats[hand_type] += 1
        
        if "Bouquet" in hand_type:
            bouquet_stats[hand_type] += 1
            # Also track "Any Bouquet"
            bouquet_stats["Any Bouquet"] += 1

    # Calculate and Print Results
    print(f"\nResults for {mode}:")
    print(f"{'Hand Type':<20} | {'Count':<10} | {'Frequency (1 in X)':<20} | {'%':<10}")
    print("-" * 70)
    
    # Sort by count (rarity)
    all_types = list(stats.keys())
    # Ensure all Bouquet types are present in the list even if 0
    for b_type in ["Bouquet A", "Bouquet B", "Bouquet C", "Bouquet D"]:
        if b_type not in all_types:
            all_types.append(b_type)
            
    sorted_types = sorted(all_types, key=lambda x: stats.get(x, 0), reverse=True)
    
    for hand_type in sorted_types:
        count = stats.get(hand_type, 0)
        freq = num_simulations / count if count > 0 else float('inf')
        percentage = (count / num_simulations) * 100
        print(f"{hand_type:<20} | {count:<10} | 1 in {freq:<15.2f} | {percentage:.2f}%")

    return stats

if __name__ == "__main__":
    print("Running Bouquet Statistics Simulation...")
    
    # Run all 3 modes
    run_simulation("Always Unlocked", num_simulations=100000)
    run_simulation("2 Jokers", num_simulations=100000)
    run_simulation("4 Jokers", num_simulations=100000)
