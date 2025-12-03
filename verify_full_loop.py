from src.jest.game_session import GameSession

def verify_full_loop():
    print("Initializing Game Session...")
    # Use 1 deck for faster depletion and higher chance of card re-use if we implemented recycling (not yet)
    session = GameSession(num_decks=1)
    
    players = ["Alice", "Bob", "Charlie"]
    
    print(f"Starting Game with players: {players}")
    session.start_game(players)
    
    print("\n--- Accumulation Phase Complete ---")
    print(f"Burnt Pile Size: {len(session.burnt_pile)}")
    for p in players:
        print(f"{p}'s Collection Size: {len(session.player_collections[p])}")
        
    print("\n--- Running Finale ---")
    final_scores = session.run_finale()
    
    print("\n--- Final Results ---")
    # Sort by score
    sorted_scores = sorted(final_scores.items(), key=lambda x: x[1], reverse=True)
    for name, score in sorted_scores:
        print(f"{name}: {score}")

if __name__ == "__main__":
    verify_full_loop()
