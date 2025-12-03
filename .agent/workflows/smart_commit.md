---
description: Automate git commits based on TDD state (Red/Green/Refactor).
---

# Smart Commit Workflow

Use this workflow to commit changes with meaningful messages derived from the current TDD state.

## 1. Assess Status
1.  Check which files have changed.
    ```bash
    git status
    ```
    - If no changes, **STOP**. Nothing to commit.

## 2. Determine TDD State
1.  Run the full test suite.
    ```bash
    python tests/run_all_tests.py
    ```
2.  **Analyze Result:**
    - **FAIL (RED):** You are in the "Specification" phase or have broken something.
    - **PASS (GREEN):** You are in the "Implementation" or "Refactor" phase.

## 3. Formulate Commit Message
Construct a commit message based on the state and the file changes.

### If State is RED (Tests Failed):
- **Prefix:** `TEST:`
- **Content:** Describe the test that is failing or the feature being specified.
- **Example:** `TEST: Add test case for Joker bouquet bonus`

### If State is GREEN (Tests Passed):
- **Decision:** Is this a new feature/fix or a cleanup?
    - **New Feature/Fix:**
        - **Prefix:** `FEAT:` or `FIX:`
        - **Content:** Describe what was implemented or fixed.
        - **Example:** `FEAT: Implement Joker bouquet bonus logic`
    - **Refactor:**
        - **Prefix:** `REFACTOR:`
        - **Content:** Describe the code improvement.
        - **Example:** `REFACTOR: Extract joker calculation to helper function`

## 4. Execute Commit
1.  Stage all changes (unless specific exclusion is needed).
    ```bash
    git add .
    ```
2.  Commit with the formulated message.
    ```bash
    git commit -m "Your Formulated Message Here"
    ```

## 5. Post-Commit Verification
1.  Confirm the commit was successful.
    ```bash
    git log -n 1
    ```
