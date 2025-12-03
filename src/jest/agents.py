from abc import ABC, abstractmethod
import random

class Agent(ABC):
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def get_action(self, game_state, valid_actions):
        """
        Decides on an action to take.
        """
        pass

class RandomAgent(Agent):
    def get_action(self, game_state, valid_actions):
        """
        Picks a random valid action.
        """
        action_type = random.choice(valid_actions)
        
        decision = {'action': action_type}
        
        # If BET, need to pick a card from collection
        if action_type == 'BET':
            collection = game_state.get('player_collection', [])
            if collection:
                decision['card_index'] = random.randint(0, len(collection) - 1)
                decision['face_up'] = random.choice([True, False])
            else:
                return {'action': 'CHECK'}

        # If EXCHANGE, need to pick a hole card to return
        elif action_type == 'EXCHANGE':
            hand = game_state.get('player_hand', [])
            if hand:
                decision['card_index'] = random.randint(0, len(hand) - 1)
            else:
                return {'action': 'CHECK'}
                
        return decision

class HumanAgent(Agent):
    def __init__(self, name, input_callback=None):
        super().__init__(name)
        self.input_callback = input_callback # Function to call to get input

    def get_action(self, game_state, valid_actions):
        """
        Pauses execution and waits for external input via the callback.
        """
        if self.input_callback:
            print(f"[{self.name}] Waiting for Human Input...")
            return self.input_callback(self.name, game_state, valid_actions)
        else:
            # Fallback for headless mode (shouldn't happen in GUI)
            print(f"[{self.name}] No input callback! Defaulting to CHECK/FOLD.")
            return {'action': 'CHECK'} if 'CHECK' in valid_actions else {'action': 'FOLD'}
