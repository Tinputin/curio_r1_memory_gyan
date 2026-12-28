# AI use

Claude wrote most of the code and drafted most of the documents. I had no Python experience before this project, only some C.

| agent and model | what I used it for | which files / parts |
|---|---|---|
| Claude (Claude Opus 5.6), in the Claude app | Explaining the task and the data, writing and explaining code | `memory.py` |
| Claude | Writing the test script and suggesting nine of the extra cases | `tests/evaluate.py` |
| Claude | Drafting documents from my answers and results | `writeup.md`, `README.md`, `DEVLOG.md`, `DECISIONS.md`, `AI_USE.md`, `agent/SETUP.md` |

**How I split the work before handing it to the agent:**
We rebuilt `memory.py` one function at a time: the simple log functions first, then retrieval, door changes, context and lessons. Claude had already built and tested a full version. I added each part to my own copy, ran it, compared the output with what was expected, and committed it.

**What I decided:**
- The retrieval weights. Claude suggested giving objects more weight. I chose equal weights for room and objects, because otherwise lessons from a completely different room could match too easily.
- Two test cases and their correct answers: "stove in a study" and "open, locked, open, locked".
- What to fix next: a room name should not be enough on its own.

**One thing the agent got wrong, and how it was caught:**
Claude's first version of `retrieve` ignored objects seen through doorways, so it missed `exp_022` for query q2. Running it on the supplied queries showed this, and the version in this repository includes those objects. My own stove test later showed another weakness that is not fixed.

**One part I wrote or rewrote fully myself, and why:**
I did not write any code file fully by myself. My own parts are the decisions and test cases listed above.

**Mock model:** not used. This is the Memory track and it needs no model.
