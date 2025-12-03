# Task List: Jest Wrapper Phase 1 - Foundation & Refactoring

## Phase 1: Foundation & Refactoring
**Goal:** Prepare the existing engine to be "wrapped" and establish the configuration source of truth.

- [x] **1. Configuration**
    - [x] Create `src/config/game_config.py` with `ECONOMY`, `ACTIONS`, and `SCORING_TABLE`.
- [x] **2. Engine Refactoring**
    - [x] Modify `TexasHoldemGame.__init__` in `src/core/game_logic.py` to accept `deck` and `joker_deck` as optional arguments.
    - [x] Ensure backward compatibility (if no deck provided, create one as before).
- [x] **3. Verification (Phase 1)**
    - [x] Run existing tests to ensure no regression.
    - [x] Create `verify_refactor.py` to test dependency injection.
