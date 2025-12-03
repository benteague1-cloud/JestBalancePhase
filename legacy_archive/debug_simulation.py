
import os
import json
from game_logic import TexasHoldemGame
from Joker_deck_constructor import create_joker_deck
from collections import defaultdict

def run_debug_sim():
    print("--- Starting Debug Simulation (Round 2) ---")
    
    # 1. Load Config
    config_path = os.path.join(os.path.dirname(__file__), 'joker_configs', 'firstReal.json')
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    # 2. Create Deck
    deck_list = create_joker_deck(config)
    
    # 3. Setup Game
    game = TexasHoldemGame(joker_deck_list=deck_list)
    for i in range(5):
        game.add_player(f"Player {i+1}")
        
    # 4. Run Loop
    num_games = 100
    bouquet_joker_seen = 0
    
    print(f"Running {num_games} games...")
    
    for i in range(num_games):
        if i % 5 == 0:
            game.reset_deck()
            
        game.play_full_hand()
        
        # Check active jokers
        jokers_in_play = []
        for p in game.players:
            if p.hole_joker: jokers_in_play.append(p.hole_joker)
        jokers_in_play.extend(game.community_jokers)
        
        has_bouquet_joker = any(j.name == "The Bouquet" for j in jokers_in_play)
        if has_bouquet_joker:
            bouquet_joker_seen += 1
            # print(f"Game {i}: 'The Bouquet' is in play!")
            
        winner_name, hand_type, all_results = game.determine_winner()
        
        if "Bouquet" in hand_type:
            print(f"Game {i}: Winner {winner_name} with {hand_type}")
            
    print("\n--- Results ---")
    print(f"Total Games: {num_games}")
    print(f"Games with 'The Bouquet' in play: {bouquet_joker_seen}")

if __name__ == "__main__":
    run_debug_sim()
