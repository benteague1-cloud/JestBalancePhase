class Card:
    """
    Represents a standard playing card with a rank and a suit.
    """
    def __init__(self, rank, suit, face_up=True):
        self.rank = rank # 2-10, Jack, Queen, King, Ace
        self.suit = suit # Hearts, Diamonds, Clubs, Spades
        self.face_up = face_up
    
    def __str__(self):
        return f"{self.rank} of {self.suit}"

    def __repr__(self):
        return f"Card('{self.rank}', '{self.suit}')"
    
    # Need to make cards hashable for use in sets/dicts in tests
    def __eq__(self, other):
        return self.rank == other.rank and self.suit == other.suit
    
    def __hash__(self):
        return hash((self.rank, self.suit))

######################
class Joker:
    def __init__(self, name, nl_effect, effect_type, effect_params=None):
        """
        Initializes a Joker card.

        Args:
            name (str): The name of the Joker (e.g., "The Fool").
            nl_effect (str): A human-readable description of the effect.
            effect_type (str): The programmable effect type (e.g., 'boost', 'wildcard').
            effect_params (dict, optional): Parameters for the effect. 
                                            Example: {'target_hand': 'Flush', 'modifier': 1.5}. 
                                            Defaults to None.
        """
        self.name = name
        self.nl_effect = nl_effect
        self.effect_type = effect_type
        self.effect_params = effect_params if effect_params is not None else {}

    def __str__(self):
        return f"Joker: {self.name} ({self.nl_effect})"

    def __repr__(self):
        return f"Joker({self.name})"
