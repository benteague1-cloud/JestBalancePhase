---
description: Run the full project test suite to verify system integrity.
---

1. Run the test runner script from the project root.
   ```bash
   python tests/run_all_tests.py
   ```
2. Analyze the output.
   - If **ALL TESTS PASSED**: The system is stable.
   - If **FAILED**: Identify the failing tests and the cause. Do not proceed with other tasks until fixed or understood.
