---
description: Refactor existing code while maintaining system stability.
---

# Refactoring Workflow

1.  **Baseline Verification**
    - Run all tests to ensure the system is currently stable (Green).
    ```bash
    python tests/run_all_tests.py
    ```
    - If tests fail, **STOP**. Fix the current state before refactoring.

2.  **Plan the Refactor**
    - Identify the code to improve.
    - Ensure no behavior changes are intended.
    - **Architecture Map (Where to look):**
        *   **Joker Definitions:** `master_joker_deck.py`
        *   **Deck Construction:** `Joker_deck_constructor.py`
        *   **Game Engine:** `game_logic.py`

3.  **Apply Changes**
    - Modify the code.
    - **Mandate:** Provide the **FULL, RUNNABLE FILE**. No snippets.

4.  **Verify**
    - **Fast Check:** Run the specific test module related to your changes first.
      ```bash
      python -m unittest tests/test_specific_module.py
      ```
    - **Full Check:** Run all tests immediately after.
    ```bash
    python tests/run_all_tests.py
    ```
    - If tests fail, **REVERT** or fix immediately. Do not leave the system in a broken state.

5.  **Constitution Check**
    - Does the refactor respect the "Three-Tiered Separation" (Specification vs Palette vs Implementation)?
