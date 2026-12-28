# Development log

## 2026-12-26
(Written on 27 December.)
- Did: chose the Memory track. Set up Python, VS Code and Git, ran the smoke test and made my first commit. Wrote `failed_actions`, `last_seen_at` and `visited` with Claude's help.
- Broke / got stuck on: I had no Python experience before this, only some C. Python itself and understanding the code were the hardest parts.
- Next: start `memory.py` again from the beginning and understand each part properly.

## 2026-12-27
- Did: restarted `memory.py` from the starter and rebuilt it one function at a time. All eight demos say ok. Published the repository on GitHub. Ran the evaluation script and added two tests of my own.
- Broke / got stuck on: `evaluate.py` gave "No such file or directory" because it was not in the `tests` folder yet. My "stove in a study" test fails, because a matching room name is enough to pass the threshold on its own.
- Noticed: demo 2 adds an event in L1 at step 12, but the run had ended in L4 with no move between them. The route correctly stays at L4.
- Next: finish the documents, edit the screen recording, add the agent logs and submit.
