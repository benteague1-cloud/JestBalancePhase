from src.core.definitions import Card, Joker
import random

class JokerDeck:
    def __init__(self, jokers_to_include):
        """
        Initializes the deck with a specific list of Joker objects.
        """
        self.cards = list(jokers_to_include)
        # (NEW) Store original cards for resetting
        self.original_cards = list(jokers_to_include)

    def reset(self):
        """Resets the deck to its original state."""
        self.cards = list(self.original_cards)

    def shuffle(self):
        random.shuffle(self.cards)

    def deal_card(self):
        if len(self.cards) == 0:
            return None
        return self.cards.pop()

    def cards_remaining(self):
        return len(self.cards)

    def __str__(self):
        return "\\n".join(str(card) for card in self.cards)

class Deck:
    def __init__(self, num_decks=1):
        """
        Initializes a deck, potentially with multiple sets of 52 cards.
        """
        ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "Jack", "Queen", "King", "Ace"]
        suits = ["Hearts", "Diamonds", "Clubs", "Spades"]
    
        self.cards = []
        for _ in range(num_decks):
            for rank in ranks:
                for suit in suits:
                    self.cards.append(Card(rank,suit))

    def shuffle(self):
        random.shuffle(self.cards)

    def deal_card(self):
        if len(self.cards) == 0:
            return None
        return self.cards.pop()

    def cards_remaining(self):
        return len(self.cards)

    def __str__(self):
        return "\n".join(str(card) for card in self.cards)

class Player:
    def __init__(self, name, agent=None):
        self.name = name
        self.hand = []
        self.hole_joker = None
        self.collection = [] # (NEW) Persistent collection for Jest
        self.agent = agent   # (NEW) Agent instance or None (for manual/passive)

    def receive_card(self, card):
        self.hand.append(card)
    
    def show_hand(self):
        return f"\n".join(str(card) for card in self.hand) + f"\nhole_joker: {self.hole_joker}"

    def clear_hand(self):
        self.hand = []
        self.hole_joker = None
    
    def get_action(self, game_state, valid_actions):
        """
        Delegates decision making to the agent.
        If no agent, raises an error (or could wait for input in a different architecture).
        """
        if self.agent:
            return self.agent.get_action(game_state, valid_actions)
        else:
            # For now, if no agent, we default to CHECK to avoid crashes during refactor
            # In Phase 9, this will block for GUI input
            return {'action': 'CHECK'}

    def __str__(self):
        return "Hand: " + "\n".join(str(card) for card in self.hand) + "\nName: " + self.name + "\nHole Joker: " + str(self.hole_joker)

