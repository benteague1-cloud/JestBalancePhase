---
description: Implement a new feature using the strict TDD loop (Red -> Green -> Refactor -> Solidify).
---

# Feature Development Workflow (TDD)

Follow this strict cycle for every new feature.

## 1. RED: Write a Failing Test (Specification)
1.  Create or update a test file in `tests/` (e.g., `tests/test_new_feature.py`).
2.  Define the expected behavior (the "Specification").
3.  Run the tests to confirm it fails.
    ```bash
    python tests/run_all_tests.py
    ```
    *   **Selective Testing Tip:** For faster feedback, run only the relevant test file during development:
        ```bash
        python -m unittest tests/test_new_feature.py
        ```
    - **Constraint:** The new test MUST fail. All old tests MUST pass.

## 2. GREEN: Make it Pass (Implementation)
1.  **Select the Correct File (Architecture Map):**
    *   **New Joker Definition?** -> Edit `master_joker_deck.py` (The Palette).
    *   **Deck Building Logic?** -> Edit `Joker_deck_constructor.py` (The Implementation).
    *   **Core Game Rules?** -> Edit `game_logic.py` (The Engine).
    *   **Helper Classes?** -> Edit `game_components.py` or `definitions.py`.
2.  Write the *simplest possible code* to make the test pass.
    - **Constraint:** Do not over-engineer. Just satisfy the test.
    - **Mandate:** You must provide the **FULL, RUNNABLE FILE** for any code you modify. No snippets.
2.  Run the tests again.
    ```bash
    python tests/run_all_tests.py
    ```
3.  Repeat until the test passes.

## 3. REFACTOR: Clean Up
1.  Improve the code quality (naming, structure, efficiency) without changing behavior.
2.  **Mandate:** Run tests after *every* change to ensure no regressions.
    ```bash
    python tests/run_all_tests.py
    ```

## 4. SOLIDIFY: Exhaustive Testing
1.  Add edge cases, boundary checks, and interaction tests to the test file.
2.  Ensure the "Roadmap Enforcer" and "Gatekeeper" tests are satisfied if applicable.
3.  Final test run.
    ```bash
    python tests/run_all_tests.py
    ```

## Constitutional Checks
- [ ] Did you provide full files?
- [ ] Did you respect the `run_tests.py` (Specification) vs `Joker_deck_constructor.py` (Implementation) separation?
- [ ] Did you check for regressions in `test_bouquet_joker_is_player_specific`?
