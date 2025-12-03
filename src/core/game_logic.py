from itertools import combinations
from src.core.definitions import Card
from src.core.game_components import Deck, Player, JokerDeck
from src.core.poker_engine import find_best_hand, get_detailed_hand_value, find_best_bouquet, find_best_4_card_hand
from src.core.joker_effects import JOKER_EFFECTS
import os
from src.config.joker_config_manager import load_joker_deck_from_json
from src.core.master_joker_deck import THE_JOKER_DECK

class TexasHoldemGame:
    def __init__(self, num_decks=2, joker_deck_list=None, deck=None, joker_deck=None):
        """
        The game now creates its OWN decks.
        It imports the 52-card GAME_JOKER_DECK from the constructor.
        
        (MODIFIED for Dynamic Config)
        Can now accept a custom joker_deck_list.
        
        (MODIFIED for Jest Wrapper)
        Can now accept injected 'deck' and 'joker_deck' objects (e.g., PersistentShoe).
        """
        self.community_cards = []
        self.community_jokers = []
        self.pot = [] # (NEW) Initialize pot
        self.players = []
        self.num_decks = num_decks # Store for reset
        
        # (NEW) Use injected deck or create new
        if deck:
            self.deck = deck
        else:
            # The deck is now created once with the specified number of packs and persists.
            self.deck = Deck(num_decks=num_decks)
            self.deck.shuffle()
        
        # (NEW) Use injected joker_deck or create new
        if joker_deck:
            self.joker_deck = joker_deck
        elif joker_deck_list is not None:
            self.joker_deck = JokerDeck(joker_deck_list)
        else:
            default_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'joker_configs', 'default.json')
            deck_list = load_joker_deck_from_json(default_path)
            self.joker_deck = JokerDeck(deck_list)

    def reset_deck(self):
        """Resets the standard playing card deck."""
        self.deck = Deck(num_decks=self.num_decks)
        self.deck.shuffle()
        # (NEW) Also reset the joker deck
        self.joker_deck.reset()
        self.joker_deck.shuffle()

    def add_player(self, name):
        self.players.append(Player(name))

    def start_new_hand(self):
        # This method no longer creates or shuffles the main deck.
        self.joker_deck.shuffle()
        for player in self.players:
            player.clear_hand()
            for i in range(2):
                card = self.deck.deal_card()
                if card: player.receive_card(card)
            player.hole_joker = self.joker_deck.deal_card()
        self.community_cards = []
        self.community_jokers = []
        self.pot = [] # (NEW) The Pot
        
    def deal_flop(self):
        for _ in range(3):
            card = self.deck.deal_card()
            if card: self.community_cards.append(card)
        joker = self.joker_deck.deal_card()
        if joker: self.community_jokers.append(joker)
  
    def deal_turn(self):
        card = self.deck.deal_card()
        if card: self.community_cards.append(card)
        joker = self.joker_deck.deal_card()
        if joker: self.community_jokers.append(joker)

    def deal_river(self):
        card = self.deck.deal_card()
        if card: self.community_cards.append(card)
        joker = self.joker_deck.deal_card()
        if joker: self.community_jokers.append(joker)

    def run_betting_round(self):
        """
        Executes a betting round where players can CHECK, BET, EXCHANGE, or FOLD.
        """
        active_players = [p for p in self.players if p.hand] # Only players with cards
        
        for player in active_players:
            # 1. Construct Game State for Agent
            game_state = {
                'player_hand': player.hand,
                'player_collection': player.collection,
                'community_cards': self.community_cards,
                'pot': self.pot
            }
            
            # 2. Determine Valid Actions
            valid_actions = ['CHECK', 'FOLD']
            
            # Can BET if collection has cards
            if len(player.collection) > 0:
                valid_actions.append('BET')
                
            # Can EXCHANGE if hand has cards (always true here) and deck has cards
            if len(player.hand) > 0 and self.deck.cards_remaining() > 0:
                valid_actions.append('EXCHANGE')
                
            # 3. Get Decision
            decision = player.get_action(game_state, valid_actions)
            action = decision.get('action')
            
            # 4. Execute Action
            if action == 'CHECK':
                pass
                
            elif action == 'BET':
                # Move card from Collection to Pot
                idx = decision.get('card_index', 0)
                if 0 <= idx < len(player.collection):
                    card = player.collection.pop(idx)
                    # Visibility logic
                    face_up = decision.get('face_up', True)
                    card.face_up = face_up
                    self.pot.append(card)
                    
            elif action == 'EXCHANGE':
                # Swap Hole Card with Deck
                idx = decision.get('card_index', 0)
                if 0 <= idx < len(player.hand):
                    # Return to bottom of shoe (simulated by inserting at 0 or just appending if shuffling not strict)
                    # Design Bible says "Bottom of Shoe". 
                    # Our Deck class is a list where pop() takes from end. So insert(0) is bottom.
                    card_to_return = player.hand.pop(idx)
                    self.deck.cards.insert(0, card_to_return)
                    
                    # Draw new card
                    new_card = self.deck.deal_card()
                    if new_card:
                        player.hand.append(new_card)
                        
            elif action == 'FOLD':
                # Move Hand to Collection
                player.collection.extend(player.hand)
                player.hand = [] # Remove from active play
                # Note: They are now "out" of this hand's showdown, 
                # but they keep their hole cards in their collection.

    def play_full_hand(self):
        """A new high-level method to run a complete hand from start to river."""
        self.start_new_hand()
        # Pre-Flop Betting? Design Bible implies "Action" is Step 3 (after Deal).
        # Let's assume one betting round per street or just one main one?
        # Design Bible: "Step 3: The Action". It seems to happen once per hand?
        # "To Stay in the Hand... must perform ONE of the following".
        # This implies a single action phase. Let's put it after the Flop? 
        # Or maybe it iterates? "There are no Blinds".
        # Let's place it after the Deal (Pre-Flop) for now, or maybe it replaces standard rounds.
        # Given "Cards are Currency", let's do it after the Flop to give some info.
        
        self.deal_flop()
        self.run_betting_round() # The Action Phase
        
        # If everyone folded, end? 
        # For now, continue dealing for the survivors.
        
        self.deal_turn()
        # Another betting round? Design Bible is slightly vague on *frequency*.
        # "Step 3" is singular. Let's assume ONE main action phase for now.
        
        self.deal_river()
    
    def show_game_state(self):
        print("\n------Game State:--------")
        print(f"Pot: {len(self.pot)} cards") # Show Pot
        print("\n------Community Cards:---")
        for card in self.community_cards:
            print(f"{card}")
        print("\n------Community Jokers:--")
        for joker in self.community_jokers:
            print(f"{joker}")

        print("\n------Players:-----------")
        for player in self.players:
            print(f"Player: {player.name}")
            for card in player.hand:
                print(f"{card}")
            if player.hole_joker:
                print(f"Hole Joker: {player.hole_joker}")
    
    # =====================================================================
    # ================= SHOWDOWN CALCULATION ENGINE (Phase 3) =============
    # =====================================================================
    
    def _get_suit_kickers(self, cards, rank_kickers_map):
        """
        Calculates suit kickers based on the 5 cards of the best hand,
        sorted in the same order as the rank kickers.
        """
        suit_map = {"Diamonds": 1, "Clubs": 2, "Hearts": 3, "Spades": 4}
        
        # Create a list of (rank_val, suit_val) tuples from the 5 best cards
        card_tuples = []
        for card in cards:
            rank_val = rank_kickers_map.get(card.rank)
            suit_val = suit_map.get(card.suit)
            if rank_val is not None and suit_val is not None:
                card_tuples.append((rank_val, suit_val))
                
        # Sort by rank (primary) and suit (secondary), both descending
        card_tuples.sort(key=lambda x: (x[0], x[1]), reverse=True)
        
        # Return just the list of suit values
        return [suit_val for _, suit_val in card_tuples]

    def _establish_game_context(self):
        """
        (MODIFIED v1.9 - Equaliser Logic)
        Establishes the global context for the hand.
        - "global_rule_change" jokers are global REGARDLESS of location
          (e.g., Inverted, Heterophobia, Equaliser).
        - "player_rule_change" jokers are global ONLY if on the community
          (e.g., Freddy, Bouquet).
        """
        context = {
            'negated_hands': [],
            'bouquet_unlocked': False,
            '4_card_unlocked': False,
            'all_jokers_negated': False # (NEW v1.9)
        }
        
        # 1. (MODIFIED v1.8) Scan ALL jokers for "True Global" rules
        all_jokers_in_play = self.community_jokers[:]
        for p in self.players:
            if p.hole_joker:
                all_jokers_in_play.append(p.hole_joker)
        
        for joker in all_jokers_in_play:
            if joker and joker.effect_type == 'global_rule_change':
                rule = joker.effect_params.get('rule')
                
                # (NEW v1.9) Check for Equaliser first.
                if rule == 'negate_all_jokers':
                    context['all_jokers_negated'] = True
                    # We still need to check for lowball, as it's a
                    # core game mechanic, not a "joker effect".
                    continue # Go to the next joker
                
                if rule == 'lowball':
                    context['lowball_active'] = True
                
                # (MODIFIED) 'negate_hand' is now calculated per-player in evaluate_all_players
                # to support the immunity logic. We DO NOT add it to the global context here.
                # elif rule == 'negate_hand':
                #     hand_to_negate = joker.effect_params.get('hand_type')
                #     if hand_to_negate:
                #         context['negated_hands'].append(hand_to_negate)
        
        # 2. (MODIFIED v1.8) Scan ONLY community jokers for "promotable" rules
        
        # (NEW v1.9) If Equaliser is active, skip this entire block.
        if context.get('all_jokers_negated'):
            return context
            
        for joker in self.community_jokers:
            if not joker:
                continue
                
            rule = joker.effect_params.get('rule')
            
            # (MODIFIED v1.8) Check for 'player_rule_change' types
            if joker.effect_type == 'player_rule_change':
                if rule == 'allow_bouquet':
                    context['bouquet_unlocked'] = True
                elif rule == 'allow_4_card_hand':
                    context['4_card_unlocked'] = True
            
            # (MODIFIED v1.8) Also check for 'global_rule_change'
            # This is specifically for 'The Bouquet'
            elif joker.effect_type == 'global_rule_change':
                 if rule == 'allow_bouquet':
                    context['bouquet_unlocked'] = True
                    
        return context
    
    def _apply_joker_modifiers(self, hand_type, hand_rank, best_hand, player_cards, active_jokers):
        """
        Applies all joker modifiers.
        (Now accepts player_cards to pass to handlers)
        Returns a tuple: (final_rank, final_hand_type)
        """
        modified_rank = float(hand_rank)
        modified_hand_type = hand_type
        
        for joker in active_jokers:
            if not joker:
                continue
            
            # (NEW v1.9) Skip this joker if it's the Equaliser itself
            if joker.effect_params.get('rule') == 'negate_all_jokers':
                continue
                
            effect_function = JOKER_EFFECTS.get(joker.effect_type)
            if effect_function:
                # Pass the *current* modified rank and type to the next function
                # This allows effects to stack
                modified_rank, modified_hand_type = effect_function(
                    modified_rank, modified_hand_type, best_hand, player_cards, joker.effect_params
                )
        return modified_rank, modified_hand_type

    def _get_player_active_jokers(self, player):
        """
        (MODIFIED v1.11.2 - REGRESSION FIX)
        Gets all jokers active for a single player (their hole joker +
        community) AND checks for player-specific rules from their HOLE JOKER.
        """
        active_jokers = []
        player_rules = {
            'allow_bouquet': False,
            'allow_4_card_hand': False,
        }
        
        # Scan the HOLE joker
        if player.hole_joker:
            active_jokers.append(player.hole_joker)
            joker = player.hole_joker
            
            # Check for player-only rules
            if joker.effect_type == 'player_rule_change':
                rule = joker.effect_params.get('rule')
                if rule == 'allow_bouquet':
                    player_rules['allow_bouquet'] = True
                elif rule == 'allow_4_card_hand':
                    player_rules['allow_4_card_hand'] = True
            
            # (REGRESSION FIX v11.2) This was incorrectly indented inside the
            # 'player_rule_change' block. It must be a separate check.
            elif joker.effect_type == 'global_rule_change':
                rule = joker.effect_params.get('rule')
                if rule == 'allow_bouquet':
                    player_rules['allow_bouquet'] = True
        
        active_jokers.extend(self.community_jokers)
        
        return active_jokers, player_rules

    def _count_jokers_by_type(self, jokers, effect_type):
        return sum(1 for joker in jokers if joker and joker.effect_type == effect_type)

    def _find_best_hand_with_wildcards(self, initial_cards, wildcard_count, context={}):
        master_deck = Deck().cards
        best_hand_so_far = ("High Card", 0, []) # (type, rank, cards)
        
        # (MODIFIED) Support any number of wildcards
        # Warning: Performance degrades factorially with wildcard_count
        if wildcard_count > 0:
            substitutions = combinations(master_deck, wildcard_count)
        else:
            return find_best_hand(initial_cards, context) # Pass context

        for sub_cards_tuple in substitutions:
            temp_pool = initial_cards + list(sub_cards_tuple)
            # Pass the context down to the core engine
            current_eval = find_best_hand(temp_pool, context)
            
            if current_eval[1] > best_hand_so_far[1]:
                best_hand_so_far = current_eval
            elif current_eval[1] == best_hand_so_far[1]:
                if not best_hand_so_far[2]:
                    best_hand_so_far = current_eval
                else:
                    current_best_details = get_detailed_hand_value(current_eval[2])
                    new_hand_details = get_detailed_hand_value(current_eval[2])
                    if (new_hand_details[1], new_hand_details[2]) > (current_best_details[1], current_best_details[2]):
                        best_hand_so_far = current_eval
        return best_hand_so_far


    def evaluate_all_players(self):
        game_context = self._establish_game_context()
        player_results = []
        
        # Use enumerate to get player_index
        for player_index, player in enumerate(self.players):
            active_jokers, player_rules = self._get_player_active_jokers(player)
            
            # (NEW v1.9) If Equaliser is active, filter out ALL jokers
            # except the Equaliser itself.
            is_negated = game_context.get('all_jokers_negated', False)
            if is_negated:
                # Keep *only* the Equaliser(s)
                active_jokers = [j for j in active_jokers if j and j.effect_params.get('rule') == 'negate_all_jokers']
            
            wildcard_count = self._count_jokers_by_type(active_jokers, 'wildcard')
            player_cards = player.hand + self.community_cards
            
            # (NEW) Calculate per-player negated hands (Immunity Logic)
            # Player is immune to their own hole joker's negation, but affected by everyone else's.
            player_negated_hands = []
            
            # 1. Add negations from Community Jokers
            for joker in self.community_jokers:
                if joker and joker.effect_type == 'global_rule_change':
                    if joker.effect_params.get('rule') == 'negate_hand':
                        player_negated_hands.append(joker.effect_params.get('hand_type'))
            
            # 2. Add negations from Opponents' Hole Jokers
            for opponent in self.players:
                if opponent == player:
                    continue # Skip self (Immunity)
                
                if opponent.hole_joker and opponent.hole_joker.effect_type == 'global_rule_change':
                     if opponent.hole_joker.effect_params.get('rule') == 'negate_hand':
                        player_negated_hands.append(opponent.hole_joker.effect_params.get('hand_type'))
            
            # Create a player-specific context
            player_context = game_context.copy()
            player_context['negated_hands'] = player_negated_hands

            # --- 1. Evaluate Best 5-Card Hand ---
            if wildcard_count > 0:
                base_type_5, base_rank_5, best_hand_5 = self._find_best_hand_with_wildcards(player_cards, wildcard_count, player_context)
            else:
                base_type_5, base_rank_5, best_hand_5 = find_best_hand(player_cards, player_context)
            
            # (MODIFIED v1.9) Skip all modifier logic if negated
            if not is_negated:
                final_rank_5, final_type_5 = self._apply_joker_modifiers(
                    base_type_5, base_rank_5, best_hand_5, player_cards, active_jokers
                )
            else:
                final_rank_5, final_type_5 = base_rank_5, base_type_5

            _, primary_5, kickers_5 = get_detailed_hand_value(list(best_hand_5))
            suits_5 = self._get_suit_kickers(list(best_hand_5), {"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "10": 10, "Jack": 11, "Queen": 12, "King": 13, "Ace": 14})
            
            # --- 2. Evaluate Best 4-Card (Bouquet) Hand (if unlocked) ---
            
            # (NEW v11.3) Initialize all Bouquet variables to defaults
            final_rank_bouquet = 0.0
            final_type_bouquet = "High Card"
            bouquet_primary = 0
            bouquet_rank_kickers = []
            bouquet_suit_kickers = []
            
            # (MODIFIED v1.9) Check BOTH global context AND player rules
            # AND check if negated
            bouquet_allowed = (game_context.get('bouquet_unlocked') or player_rules.get('allow_bouquet')) and not is_negated
            
            if bouquet_allowed:
                # (Unpacking bug fixed in v8)
                b_rank, b_type, b_cards, b_primary, b_kickers, b_suits = find_best_bouquet(player_cards)
                
                # Only proceed if a valid Bouquet was found (rank > 0)
                if b_rank > 0:
                    # (MODIFIED v1.11.1 - ARG FIX) Swapped b_rank and b_type
                    if not is_negated:
                        final_rank_bouquet, final_type_bouquet = self._apply_joker_modifiers(
                            b_type, b_rank, b_cards, player_cards, active_jokers
                        )
                    else:
                        final_rank_bouquet, final_type_bouquet = b_rank, b_type
                        
                    # Store bouquet-specific values
                    bouquet_primary = b_primary
                    bouquet_rank_kickers = b_kickers
                    bouquet_suit_kickers = b_suits
            
            # --- (NEW) 3. Evaluate Best 4-Card (Freddy) Hand (if allowed) ---
            
            # (NEW v11.3) Initialize all Freddy variables to defaults
            final_rank_freddy = 0.0
            final_type_freddy = "High Card"
            freddy_primary = 0
            freddy_rank_kickers = []
            freddy_suit_kickers = []
            
            # (MODIFIED v1.9) Check BOTH global context AND player rules
            # AND check if negated
            freddy_allowed = (game_context.get('4_card_unlocked') or player_rules.get('allow_4_card_hand')) and not is_negated
            
            if freddy_allowed:
                # (MODIFIED v1.5) Pass the context to check for negations
                f_rank, f_type, f_cards, f_primary, f_kickers, f_suits = find_best_4_card_hand(player_cards, player_context)
                
                # Only proceed if a valid 4-card hand was found (rank > 0)
                if f_rank > 0:
                    # (MODIFIED v1.11.1 - ARG FIX) Swapped f_rank and f_type
                    if not is_negated:
                        final_rank_freddy, final_type_freddy = self._apply_joker_modifiers(
                            f_type, f_rank, f_cards, player_cards, active_jokers
                        )
                    else:
                        final_rank_freddy, final_type_freddy = f_rank, f_type
                        
                    # Store freddy-specific values
                    freddy_primary = f_primary
                    freddy_rank_kickers = f_kickers
                    freddy_suit_kickers = f_suits
            
            # --- 4. Compare and Select Best Hand ---
            
            # Find the highest rank among the three possibilities
            # (We use -1 as a default to ensure 0.0 rank hands don't get chosen)
            best_rank_found = max(final_rank_5, final_rank_bouquet, final_rank_freddy, -1.0)

            if best_rank_found == final_rank_5:
                # 5-card hand is best
                final_hand_type = final_type_5
                final_rank = final_rank_5
                final_primary = primary_5
                final_rank_kickers = kickers_5
                final_suit_kickers = suits_5
            elif best_rank_found == final_rank_bouquet:
                # Bouquet is best
                final_hand_type = final_type_bouquet
                final_rank = final_rank_bouquet
                final_primary = bouquet_primary
                final_rank_kickers = bouquet_rank_kickers
                final_suit_kickers = bouquet_suit_kickers
            elif best_rank_found == final_rank_freddy:
                # 4-card Freddy hand is best
                final_hand_type = final_type_freddy
                final_rank = final_rank_freddy
                final_primary = freddy_primary
                final_rank_kickers = freddy_rank_kickers
                final_suit_kickers = freddy_suit_kickers
            else:
                # This should only happen if all hands are invalid (e.g., < 5 cards)
                # We default to the 5-card hand's (already evaluated) High Card
                final_hand_type = final_type_5
                final_rank = final_rank_5
                final_primary = primary_5
                final_rank_kickers = kickers_5
                final_suit_kickers = suits_5


            # --- 5. Apply Global Context Modifiers (Lowball) ---
            if game_context.get('lowball_active'):
                # Invert all ranking values
                final_rank = 11 - final_rank 
                final_primary = 15 - final_primary
                final_rank_kickers = [15 - k for k in final_rank_kickers]
                # (This fix was from v6, and is still present)
                final_suit_kickers = [5 - s for s in final_suit_kickers]
                # (This fix was from v7, and is still present)
                final_tie_breaker = player_index # Higher index (e.g., 1) wins
            else:
                # (This fix was from v7, and is still present)
                final_tie_breaker = -player_index # Lower index (e.g., 0 via -0) wins
            
            # Store ALL results for sorting
            player_results.append([
                player.name, 
                final_hand_type, 
                final_rank, 
                None, # We don't need best_hand cards, just the values
                final_primary, 
                final_rank_kickers,
                final_suit_kickers,
                final_tie_breaker # (Item index 7)
            ])
            
        return player_results

    def determine_winner(self):
        player_results = self.evaluate_all_players()
        
        def sort_key(player):
            # Sort by:
            # 1. Final Rank (player[2])
            # 2. Primary Value (player[4])
            # 3. Rank Kickers (player[5])
            # 4. Suit Kickers (player[6])
            # 5. Final Tie-Breaker (player[7])
            return (player[2], player[4], player[5], player[6], player[7])
        
        player_results.sort(key=sort_key, reverse=True)
        
        winner_data = player_results[0]
        # (MODIFIED) Return the full results list so we can track stats for ALL players
        # We still return the winner info as the first two elements for backward compatibility if needed,
        # but the third element is the full list.
        return winner_data[0], winner_data[1], player_results
