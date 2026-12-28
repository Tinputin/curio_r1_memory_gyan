# Curio Round 1: Memory (Track 1)

By Gyan. A memory that keeps lessons from earlier places separate from what happened in the current run, and shows the sources when they disagree.

- **Python:** 3.10 or newer (built with 3.15.3)
- **Screen recording:** https://youtu.be/GQNV2Wy8xFY
- **Write-up:** [writeup.md](writeup.md)

## Install

```bash
git clone https://github.com/Tinputin/curio_r1_memory_gyan.git
cd curio_r1_memory_gyan
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

Run both commands from the track folder:

```bash
cd round1/track1_memory
python starter/run_demos.py     # writes outputs/demo_*.json
python tests/evaluate.py        # prints the results and ablations
```

`evaluate.py` prints some FAIL lines. These are real failures, explained in the write-up.

## Where things are

| Path | What it is |
|---|---|
| `round1/track1_memory/starter/memory.py` | The memory |
| `round1/track1_memory/outputs/` | The eight demo results |
| `round1/track1_memory/tests/evaluate.py` | Extra scenarios, metrics and ablations |
| `writeup.md` | Design, results, ablation, failures and next steps |
| `DEVLOG.md`, `DECISIONS.md` | Daily log and technical decisions |
| `AI_USE.md`, `agent/` | How AI was used, setup and raw logs |

The rest of the repository is the original Curio kit.

## Interface changes

None. `add_event`, `get_context` and `get_start_information` keep their inputs and outputs.

## What is incomplete

All eight required demos work. Known problems that are not fixed:
- Different names for the same kind of room ("lounge" and "living room") do not match.
- A matching room name is enough on its own to return a lesson.
- A door found locked from one side is not updated on the other side.
- The two lesson topics in `consolidate` are written by hand.
