"""Measures Track 1 on the supplied cases and on extra scenarios, then runs two ablations.

    cd round1/track1_memory && python tests/evaluate.py
"""
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DATA / "starter"))
from memory import Memory, load_events  # noqa: E402

PRIOR = DATA / "prior_experiences.json"
SITUATIONS = {q["id"]: q["situation"] for q in json.loads((DATA / "test_situations.json").read_text())}

# (name, situation, the experience that should be in the top 3; None = nothing should come back)
SUPPLIED = [
    ("q1", SITUATIONS["q1_retrieve"], "exp_003"),
    ("q2", SITUATIONS["q2_kitchen_glimpse"], "exp_022"),
    ("q3", SITUATIONS["q3_conflict"], "exp_001"),
    ("q4", SITUATIONS["q4_occlusion"], "exp_008"),
    ("q5", SITUATIONS["q5_unknown"], None),
]
OWN = [
    ("closet", {"location_type": "closet", "visible": ["vacuum"], "mission": "find cup"}, "exp_018"),
    ("office sign", {"location_type": "corridor", "visible": ["sign"], "mission": "find printer"}, "exp_011"),
    ("office desk", {"location_type": "office", "visible": ["desk", "lamp"],
                     "mission": "find cup next to saucer"}, "exp_008"),
    ("garden", {"location_type": "garden", "visible": ["bench"], "mission": "find cup"}, None),
    ("lounge (other word for living room)", {"location_type": "lounge", "visible": ["sofa"],
                                             "mission": "find cup next to saucer"}, "exp_006"),
    ("bathroom sink is not a kitchen", {"location_type": "bathroom", "visible": ["sink", "mirror"],
                                        "mission": "avoid kitchen"}, None),
    ("stove in a study", {"location_type": "study", "visible": ["stove"], "mission": "find shelf"}, "exp_022"),
]


def move(step, room, direction, arrived=None):
    """Make a move event. No `arrived` means the door was locked."""
    outcome = {"status": "success"} if arrived else {"status": "failed", "reason": "door_locked"}
    return {"step": step, "location_id": room, "observed": [],
            "action": {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": direction},
            "outcome": outcome, "arrived_at": arrived or room}


# (name, events, room, direction, the door states history should hold, oldest first)
DOORS = [
    ("supplied: locked, open, locked", load_events(DATA / "current_run_door_changes.jsonl"),
     "L1", "N", ["locked", "open", "locked"]),
    ("own: changes three times", [move(1, "A", "N"), move(2, "A", "N", "B"), move(3, "B", "S", "A"),
                                  move(4, "A", "N"), move(5, "A", "N", "B")],
     "A", "N", ["locked", "open", "locked", "open"]),
    ("own: locked from the other side", [move(1, "A", "N", "B"), move(2, "B", "S")],
     "A", "N", ["open", "locked"]),
    ("own: empty run", [], "A", "N", []),
    ("own: open, locked, open, locked", [move(1, "A", "N", "B"), move(2, "B", "S", "A"), move(3, "A", "N"),
                                         move(4, "A", "N", "B"), move(5, "B", "S", "A"), move(6, "A", "N")],
     "A", "N", ["open", "locked", "open", "locked"]),
]


def score_retrieval(cases, use_glimpses=True, **options):
    mem, right = Memory(PRIOR), 0
    for name, situation, expected in cases:
        if not use_glimpses:
            situation = {k: v for k, v in situation.items() if k != "glimpses"}
        ids = [exp["id"] for exp, _ in mem.retrieve(situation, **options)]
        ok = (ids == []) if expected is None else (expected in ids)
        right += ok
        print(f"    {'pass' if ok else 'FAIL'}  {name}: wanted {expected}, got {ids}")
    print(f"    = {right}/{len(cases)}")


def score_doors():
    right = 0
    for name, events, room, direction, expected in DOORS:
        mem = Memory(PRIOR)
        for event in events:
            mem.add_event(event)
        states = [b.fact.split()[-1] for b in mem.door_history(room, direction)]
        ok = states == expected
        right += ok
        print(f"    {'pass' if ok else 'FAIL'}  {name}: wanted {expected}, got {states}")
    print(f"    = {right}/{len(DOORS)}")


for title, options in [("FULL SYSTEM", {}),
                       ("ABLATION: no threshold", {"threshold": 0}),
                       ("ABLATION: no glimpses", {"use_glimpses": False})]:
    print(title)
    print("  retrieval, supplied cases")
    score_retrieval(SUPPLIED, **options)
    print("  retrieval, own cases")
    score_retrieval(OWN, **options)
print("DOORS (full system)")
score_doors()
