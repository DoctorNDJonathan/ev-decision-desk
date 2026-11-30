# Prompt log — EV Decision Desk (PromptEd 2026)

| Date | Tool / model | Prompt (summary) | Output | Refinement and why |
| --- | --- | --- | --- | --- |
| 2026-11-30 | Claude Opus 5.5 (claude.ai project) | Plan a simulation artefact teaching analyst decision making in Python on EV sales data, for the PromptEd form | Concept: EV Decision Desk, six CRISP-DM rounds scored in INR profit | Added competition details from LinkedIn post; switched to open-source repo + Streamlit Cloud |
| 2026-11-30 | Claude Opus 5.5 | Give build steps and requirements | Build runbook doc, requirements.txt, timeline | Raised cost/margin ratio to 0.25 so the threshold lesson survives (0.025 made "call everyone" optimal) |
| 2026-11-30 | Claude Opus 5.5 (device access to local folder) | Build it in my local folder; Kaggle S6E9 data added | Phase 0 scaffold, Phase 1 data pipeline + verified numbers | See Phase 1 notes in docs/verified_numbers.md |
| 2026-11-30 | Claude Opus 5.5 (device access) | Phase 1 review: "go with your recommendation" (no hard budget; MNAR 3%/25%) | Regenerated data; locked docs/verified_numbers.md | Budget removed because a top-700 cap hid the leakage damage (1.46 vs 1.47 crore); MNAR raised because the flag gained only ~2 lakh at 4%/12% (now +9.5 lakh) |
| 2026-11-30 | Claude Opus 5.5 (device access) | Phase 2: engine and tests | engine/simulate.py (one decision path → results), scoring.py (12-point rubric), content/code_snippets.py, 11 pytest tests | R1 chart menu rebuilt around real signals found in the data (subsidy 27.4% vs 0.7% buy rate; age, gender, car type near-flat); added a test that downloaded code reproduces the app's profit exactly |
