# Jest Wrapper Implementation Plan (Phased)

## Goal Description
Implement the "Jest" Wrapper Architecture (`Roadmap 12`) in manageable, verifiable chunks. This approach prioritizes stability and testing at each step.

## User Review Required
> [!NOTE]
> This plan is divided into 6 Phases (0-5). We will stop after each phase to verify, commit, and review.

## Phase 0: Project Restructuring
**Goal:** Organize the codebase according to `TargetFileStructure.md` to separate the Core Engine from the Jest Wrapper.

### 1. Directory Creation
- Create `/src/config`, `/src/core`, `/src/jest`, `/src/gui`, `/src/utils`.
- Create `/tests/core`, `/tests/jest`, `/tests/integration`.
- Create `/legacy_archive`.

### 2. File Migration
- **Move to `/src/core`**: `poker_engine.py`, `game_logic.py`, `definitions.py`, `game_components.py`, `master_joker_deck.py`, `joker_effects.py`.
- **Move to `/src/config`**: `joker_config_manager.py`, `/joker_configs`.
- **Move to `/src/gui`**: `simulation_gui.py` -> `single_hand_gui.py`.
- **Move to `/src/utils`**: `manage_joker_decks.py`, `simulation_stats.py`.
- **Move to `/legacy_archive`**: `Last_good_fix_*.py`, `read_bin.py`, `read_results.py`, `debug_*.py`, `reproduce_bouquet.py`, `calculate_bouquet_stats.py`, `deck_config_playground.py`.

### 3. Import Fixes
- Update imports in all moved files to reflect the new structure (e.g., `from core.definitions import Card`).

### 4. Verification (Phase 0)
- **Action:** Run existing tests (after updating their imports) to ensure the restructuring didn't break the engine.
- **Git:** Commit changes: "refactor: Restructure project files into src/core, src/jest, src/config"

---

## Phase 1: Foundation & Refactoring
**Goal:** Prepare the existing engine to be "wrapped" and establish the configuration source of truth.

### 1. Configuration
#### [NEW] [src/config/game_config.py](file:///c:/Users/bente/Desktop/coding/Jest%20Project/poker_game/newcontbrute1810/continuanceafter1810/Jest_Variant/Jest_Project/2410/3010/Post3010/0311/0511/Post0511/0711/TestBranch/FIXbranch1811/FIXED1811/src/config/game_config.py)
- Implement `ECONOMY`, `ACTIONS`, and `SCORING_TABLE` dictionaries.

### 2. Engine Refactoring
#### [MODIFY] [src/core/game_logic.py](file:///c:/Users/bente/Desktop/coding/Jest%20Project/poker_game/newcontbrute1810/continuanceafter1810/Jest_Variant/Jest_Project/2410/3010/Post3010/0311/0511/Post0511/0711/TestBranch/FIXbranch1811/FIXED1811/src/core/game_logic.py)
- Modify `TexasHoldemGame.__init__` to accept `deck` and `joker_deck` as optional arguments.
- Ensure backward compatibility (if no deck provided, create one as before).

### 3. Verification (Phase 1)
- **Action:** Run existing tests to ensure no regression.
- **Action:** Create a simple script `verify_refactor.py` that instantiates `TexasHoldemGame` with an external deck and deals a hand, confirming the external deck is depleted.
- **Git:** Commit changes: "feat: Implement game_config and refactor engine for dependency injection"

---

## Phase 2: The Game Session Wrapper (Persistence)
**Goal:** Implement the `GameSession` class that manages the persistent shoe across multiple hands.

### 1. Game Session Logic
#### [NEW] [src/jest/game_session.py](file:///c:/Users/bente/Desktop/coding/Jest%20Project/poker_game/newcontbrute1810/continuanceafter1810/Jest_Variant/Jest_Project/2410/3010/Post3010/0311/0511/Post0511/0711/TestBranch/FIXbranch1811/FIXED1811/src/jest/game_session.py)
- Implement `GameSession` class.
- Initialize `PersistentShoe` (Main Deck) and `JokerShoe`.
- Implement `start_game()` loop (5 hands).
- Implement `run_hand()`:
    - Instantiate `TexasHoldemGame` passing the persistent shoes.
    - Run `play_full_hand()`.
    - **Crucial:** Implement "Harvesting" (move cards to Burnt Pile/Collection).

### 2. Verification (Phase 2)
- **Action:** Create `tests/jest/test_game_session_persistence.py`.
    - Test: `test_shoe_depletion`: Run 2 hands, verify main deck count decreases correctly.
    - Test: `test_burnt_pile`: Verify cards from Hand 1 end up in burnt pile (mocked).
- **Git:** Commit changes: "feat: Implement GameSession and persistent shoe logic"

---

## Phase 3: The Finale Logic (Portfolio Evaluator)
**Goal:** Implement the algorithmic scorer for the end-game.

### 1. Portfolio Evaluator
#### [NEW] [src/jest/portfolio_evaluator.py](file:///c:/Users/bente/Desktop/coding/Jest%20Project/poker_game/newcontbrute1810/continuanceafter1810/Jest_Variant/Jest_Project/2410/3010/Post3010/0311/0511/Post0511/0711/TestBranch/FIXbranch1811/FIXED1811/src/jest/portfolio_evaluator.py)
- Implement `evaluate_collection(cards)` using the greedy algorithm.
- Integrate `SCORING_TABLE` from `src/config/game_config.py`.

### 2. Verification (Phase 3)
- **Action:** Create `tests/jest/test_portfolio_evaluator.py`.
    - Test cases for various collections (e.g., "Royal Flush + Pair", "No Hands", "8-of-a-kind").
- **Git:** Commit changes: "feat: Implement PortfolioEvaluator for finale scoring"

---

## Phase 4: Full Integration & Economy
**Goal:** Connect the Wrapper to the Evaluator and implement the Betting/Exchange economy.

### 1. Integration
#### [MODIFY] [src/jest/game_session.py](file:///c:/Users/bente/Desktop/coding/Jest%20Project/poker_game/newcontbrute1810/continuanceafter1810/Jest_Variant/Jest_Project/2410/3010/Post3010/0311/0511/Post0511/0711/TestBranch/FIXbranch1811/FIXED1811/src/jest/game_session.py)
- Integrate `PortfolioEvaluator` into `run_finale()`.
- Implement `resolve_harvest()` fully (distributing cards to winners/losers).

### 2. Verification (Phase 4)
- **Action:** Run a full 5-hand simulation script `verify_full_loop.py`.
- **Git:** Commit changes: "feat: Complete Jest Wrapper integration"

---

## Phase 5: High-Performance Simulation & Analysis
**Goal:** Build a dedicated, high-speed simulator capable of running 100k+ **Complete Jest Games** (5 Accumulation Hands + 1 Finale Round) to analyze the economy and balance.

### 1. Simulation Engine
#### [NEW] [src/utils/meta_simulation_runner.py](file:///c:/Users/bente/Desktop/coding/Jest%20Project/poker_game/newcontbrute1810/continuanceafter1810/Jest_Variant/Jest_Project/2410/3010/Post3010/0311/0511/Post0511/0711/TestBranch/FIXbranch1811/FIXED1811/src/utils/meta_simulation_runner.py)
- A headless (no GUI) runner optimized for speed.
- **Core Loop:** Instantiates `GameSession`, runs `start_game()` (which executes 5 hands + finale), and records the final results.
- Tracks "Meta-Stats":
    - Average Finale Score.
    - Frequency of Jest Hands (8-of-a-kind, etc.).
    - Economy Health (Burnt Pile size vs Collection size).
    - Joker "Meta-Win-Rate" (Does holding this Joker lead to a high Finale score?).

### 2. Analysis Tools
- Implement data export to JSON/CSV for external analysis.
- (Optional) Build a simple dashboard or update `simulation_gui.py` to visualize these aggregate stats.

### 3. Verification (Phase 5)
- **Action:** Run a 10,000 game batch. Verify performance and data integrity.
- **Git:** Commit changes: "feat: Add high-performance meta-simulation runner"
