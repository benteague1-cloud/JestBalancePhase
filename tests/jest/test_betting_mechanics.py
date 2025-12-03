import pytest
from src.core.game_logic import TexasHoldemGame
from src.core.game_components import Deck, Card, Player
from src.jest.agents import Agent

class MockAgent(Agent):
    def __init__(self, name, actions_to_take):
        super().__init__(name)
        self.actions_to_take = actions_to_take # list of dicts
        self.action_index = 0

    def get_action(self, game_state, valid_actions):
        if self.action_index < len(self.actions_to_take):
            action = self.actions_to_take[self.action_index]
            self.action_index += 1
            return action
        return {'action': 'CHECK'}

def test_betting_mechanics_bet():
    """Test that BET moves a card from collection to pot."""
    game = TexasHoldemGame()
    p1 = Player("P1")
    p1.collection = [Card("Ace", "Spades"), Card("King", "Hearts")]
    p1.hand = [Card("2", "Clubs")] # Needs a hand to be active
    
    # Agent will BET index 0 (Ace of Spades)
    agent = MockAgent("P1", [{'action': 'BET', 'card_index': 0}])
    p1.agent = agent
    
    game.players = [p1]
    game.pot = []
    
    game.run_betting_round()
    
    assert len(game.pot) == 1
    assert game.pot[0].rank == "Ace"
    assert len(p1.collection) == 1
    assert p1.collection[0].rank == "King"

def test_betting_mechanics_exchange():
    """Test that EXCHANGE swaps a hole card with the deck."""
    game = TexasHoldemGame()
    p1 = Player("P1")
    p1.hand = [Card("2", "Clubs")]
    p1.collection = []
    
    # Deck setup: Top card is Queen, Bottom (insert target) is irrelevant for this check
    game.deck.cards = [Card("Queen", "Diamonds")] 
    
    # Agent will EXCHANGE index 0 (2 of Clubs)
    agent = MockAgent("P1", [{'action': 'EXCHANGE', 'card_index': 0}])
    p1.agent = agent
    
    game.players = [p1]
    
    game.run_betting_round()
    
    # Hand should now have Queen
    assert len(p1.hand) == 1
    assert p1.hand[0].rank == "Queen"
    
    # Deck should have 2 of Clubs at the bottom (index 0)
    assert game.deck.cards[0].rank == "2"

def test_betting_mechanics_fold():
    """Test that FOLD moves hand to collection and clears hand."""
    game = TexasHoldemGame()
    p1 = Player("P1")
    p1.hand = [Card("2", "Clubs"), Card("3", "Hearts")]
    p1.collection = []
    
    agent = MockAgent("P1", [{'action': 'FOLD'}])
    p1.agent = agent
    
    game.players = [p1]
    
    game.run_betting_round()
    
    assert len(p1.hand) == 0
    assert len(p1.collection) == 2
    assert p1.collection[0].rank == "2"
