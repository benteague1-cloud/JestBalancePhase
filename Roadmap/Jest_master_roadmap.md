Jest Master Implementation & Balancing Pipeline

Target Agent: Google Antigravity
Version: 3.1 (Integrated Spec + Tooling Requirements)
Reference: V0Spec.md, DesignBible v1.7
Directives: Execute strictly in chronological order. Do not advance to Phase N+1 until Phase N assertions pass.

PHASE 1: THE ARCHITECTURE BUILD (The Wrapper)

Status: PENDING
Objective: Construct the "Jest" Meta-Game Wrapper (GameSession) that encapsulates the existing TexasHoldemGame.

1.1 The Bridge (Configuration)

Action: Create src/config/game_config.py.

Mandate: Do not hardcode values. Copy the dictionaries exactly from V0Spec.md:

ECONOMY: Must include NUM_HANDS=5, CARDS_IN_SHOE=104, WINNER_BOARD_PICKS=2.

Crucial: ACTIONS dictionary defining cost/destinations (e.g., "BET" moves from collection -> pot).

SCORING_TABLE: The full 5000pt to 5pt scale.

1.2 The Chassis (GameSession Controller)

Action: Create src/jest/game_session.py.

Class Structure: class GameSession:

__init__: Initialize self.main_shoe (104 cards) and self.burnt_pile (empty).

start_game(): The master loop. Calls seed_collections() -> Loop 5x run_hand() -> run_finale().

Method Spec: run_hand() (The Interceptor):

Must instantiate TexasHoldemGame injecting the existing main_shoe.

Interception Logic: When Agent requests BET:

Verify Agent has card in collection.

Move card collection -> pot.

Signal TexasHoldemGame that bet occurred.

Method Spec: resolve_harvest() (The Cleanup):

Distribute Pot to Winner.

Winner picks ECONOMY['WINNER_BOARD_PICKS'] from Board.

Runner-Up picks ECONOMY['RUNNER_UP_BOARD_PICKS'].

Burnt Logic: Losers' Hole Cards -> self.burnt_pile. All Jokers -> self.burnt_pile.

1.3 The Scorer (Portfolio Evaluator)

Action: Create src/jest/portfolio_evaluator.py.

Context (Research Required): This is a variation of the Set Packing Problem or Knapsack Problem.

Algorithm: Implement the "Greedy Sorter" defined in V0Spec.md.

Sort: Collection by Rank (Desc) + Suit.

Scan: Iterate SCORING_TABLE from JEST_8_KIND down to PAIR.

Extract: If hand found, remove those cards, add points, restart scan.

Unit Test: Ensure a 10-card flush counts as CRIMSON_TIDE (2000pts), not just a Flush (200pts).

PHASE 2: SYSTEM INTEGRITY (The Physics Check)

Status: BLOCKED (Requires Phase 1)
Objective: Verify the closed economy and rule enforcement.

2.1 Conservation of Matter (The 104 Check)

Execution: Run verify_full_loop.py with the new GameSession.

Assertion: len(main_shoe) + len(burnt_pile) + sum(collections) + len(hands) + len(board) == 104.

Critical Check: Verify burnt_pile grows after every hand. If it stays at 0, the resolve_harvest logic is broken.

2.2 The Exchange Gate (Action Validity)

Scenario: Player A attempts "Exchange" immediately Pre-Flop.

Assertion: Action Denied (Must wait for a Bet).

Scenario: Player A Exchanges, Betting Round continues, Player A tries to Exchange again.

Assertion: Action Denied (Max 1 per round).

2.3 The "Jest" Detection

Unit Test: Feed portfolio_evaluator.py a mock collection of 8 Aces and 2 Kings.

Assertion: Score must be 5000 (Jest) + 20 (Pair) = 5020.

Failure State: If score is 400 (Quads) + 400 (Quads)... the Greedy Sorter is failing to prioritize the top of the table.

PHASE 3: AGENT COMPETENCE (The Brain Transplant)

Status: BLOCKED (Requires Phase 2)
Objective: Agents must stop playing "Poker" and start playing "Jest".

3.1 The Utility Function

Action: Update src/jest/agents.py -> BaseAgent.calculate_ev().

Logic:

Hand_EV: Probability of winning the pot (Standard Poker).

Collection_EV: Value of hole cards if folded/kept (Unique to Jest).

Decision: If Collection_EV > Hand_EV, the Agent must FOLD.

3.2 The Rationality Check

Run: 100 Games.

Metric: Monitor Fold_Rate.

Pass Condition: Agents should fold ~60-80% of hands to "harvest" cards for their collection.

Fail Condition: Agents never fold (Old Poker Logic).

PHASE 4: BALANCING & TUNING (The Control Room)

Status: BLOCKED (Requires Phase 3)
Objective: Tune game_config.py using the jest_balancing_workflow.md methodology.

4.1 The Economy Baseline

Tooling Requirement: Use optuna or scikit-optimize (Bayesian Optimization). Do not use random guessing.

Goal: 40% Hand VP / 60% Finale VP.

Tuning Knob: Adjust ECONOMY['WINNER_BOARD_PICKS'].

Insight: Reducing this from 2 to 1 makes Hand Wins much less valuable for the Finale.

4.2 The Rarity Calibration

Tooling Requirement: Use matplotlib or seaborn to generate Frequency Histograms.

Tool: calculate_super_hands.py.

Action: Update SCORING_TABLE in game_config.py based on the 1,000,000 deal histogram.

Warning: Ensure CRIMSON_TIDE (10+ card flush) is mathematically possible before assigning it points.

4.3 The Joker Injection

Action: Enable Jokers.

Check: Monitor Exchange rates. If Jokers make Exchanges too powerful, increase ACTIONS['EXCHANGE']['cost_qty'] to 2 cards.

PHASE 5: STRESS TESTING

Status: BLOCKED (Requires Phase 4)

5.1 The Empty Shoe Handler

Scenario: Game goes to Turn 100 (Unlikely but possible). Main Shoe is empty.

Requirement: GameSession must detect len(main_shoe) == 0 and trigger a Reshuffle of Burnt Pile OR End Hand.

Assertion: The game must not crash with IndexError: pop from empty list.

MASTER CHECKLIST FOR AGENT

[ ] Implement src/config/game_config.py (Strict copy of V0Spec).

[ ] Implement GameSession with resolve_harvest logic.

[ ] Implement PortfolioEvaluator with Greedy Sorter (Ref: Set Packing).

[ ] Pass Conservation of Matter Test (104 Cards).

[ ] Pass Exchange Gate Test (1 per round).

[ ] Update Agent Logic to use calculate_ev.

[ ] Install optuna or scikit-optimize for Phase 4.

[ ] Run Phase 4 Balancing Loop.