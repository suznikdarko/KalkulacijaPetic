# Project Rules (KalkulacijaPetica)

## Testing After Every Change
- **Write tests for new/changed features**: After every change to the application, add or update Playwright tests in `Testi/` covering the new or modified functionality (clicks, dropdowns, inputs, calculations, and UI behavior).
- **Run the full test suite**: After making changes and updating tests, run all tests in `Testi/` (the same `python -m pytest` suite launched by `Testi\run_tests.bat`) and report the exact pass/fail result so the user can verify everything passes.
  - Note: run `python -m pytest` in `Testi\` directly from the agent shell rather than invoking `run_tests.bat` (because `run_tests.bat` ends with `cmd /k` to stay open for interactive double-clicks).
