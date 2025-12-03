from src.core.definitions import Card
from src.core.poker_engine import find_best_hand

def debug_hand():
    cards = [
        Card("Ace", "Hearts"), Card("Ace", "Diamonds"), Card("Ace", "Clubs"), Card("Ace", "Spades"),
        Card("2", "Hearts"), Card("2", "Clubs")
    ]
    
    print(f"Input cards: {[str(c) for c in cards]}")
    
    hand_type, rank, best_cards = find_best_hand(cards)
    
    print(f"Result: Type={hand_type}, Rank={rank}")
    print(f"Best Cards: {[str(c) for c in best_cards]}")

if __name__ == "__main__":
    debug_hand()
