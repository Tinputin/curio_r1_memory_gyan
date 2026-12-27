"""Track 1 starter. Loading, storage and the interface are done. The thinking is yours.

Replace every `raise NotImplementedError`. You may change anything, as long as the three
Round 2 functions (add_event, get_context, get_start_information) keep their inputs and outputs.
"""
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}
KITCHEN_CUES = {"fridge", "stove", "sink", "counter"}
def overlap(a, b):
    """How similar two lists are: 0.0 = nothing shared, 1.0 = identical."""
    a, b = set(a), set(b)
    if not a | b:
        return 0.0
    return len(a & b) / len(a | b)
@dataclass
class Belief:
    """One remembered fact, with where it came from (provenance)."""
    fact: str                      # e.g. "door N of L1 is locked"
    location: str | None           # e.g. "L1"
    source: str                    # step number ("step:9") or experience id ("exp_001")
    observed_at: int | str         # step number, or a date for prior experiences
    confidence: float              # 0 to 1
    status: str = "known"          # known | unknown | inferred | contradicted
    kind: str = "observed"         # observed | inferred
    persistence: str = "temporary" # persistent (e.g. "kitchens have fridges") | temporary (e.g. "door locked now")
    supporting: list = field(default_factory=list)   # sources that agree
    counterexamples: list = field(default_factory=list)


class Memory:
    def __init__(self, prior_path):
        self.prior = json.loads(Path(prior_path).read_text())
        self.events = []      # current-run events, in order
        self.beliefs = []     # Belief objects, built from events and consolidation

    # ------------------------------------------------------------ prior layer
    def _objects_in(self, situation):
        """Every object in a situation: in the room, or glimpsed through a doorway."""
        objects = list(situation.get("visible", []))
        for detection in situation.get("detections", []):
            objects.append(detection["label"])
        glimpses = situation.get("glimpses") or (situation.get("last_outcome") or {}).get("glimpses", {})
        for seen in glimpses.values():
            objects.extend(seen)
        return objects

    def retrieve(self, situation, k=3, threshold=0.35):
        """Return up to k relevant prior experiences as [(experience, score), ...], best first."""
        scored = []
        for exp in self.prior:
            old = exp["situation"]
            room = 1.0 if old["location_type"] == situation.get("location_type") else 0.0
            objects = overlap(old["visible"], self._objects_in(situation))
            mission = overlap(old["mission"].split(), situation.get("mission", "").split())
            score = 0.4 * room + 0.4 * objects + 0.2 * mission
            if score >= threshold:
                scored.append((exp, round(score, 2)))
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return scored[:k]
    # ------------------------------------------------------- current-run layer
    def add_event(self, event):
        self.events.append(event)
        self._update_beliefs(event)

    def door_history(self, room, direction):
        """Every belief about one door, oldest first."""
        prefix = f"door {direction} of {room} is "
        return [b for b in self.beliefs if b.fact.startswith(prefix)]

    def _set_door(self, room, direction, state, step):
        fact = f"door {direction} of {room} is {state}"
        source = f"step:{step}"
        history = self.door_history(room, direction)
        if history:
            current = history[-1]
            if current.fact == fact:                 # same state again: more support
                current.supporting.append(source)
                return
            current.status = "contradicted"          # state changed: keep the old belief, but mark it
            current.counterexamples.append(source)
        self.beliefs.append(Belief(fact=fact, location=room, source=source,
                                   observed_at=step, confidence=0.9))

    def _update_beliefs(self, event):
        action, outcome = event["action"], event["outcome"]
        if action["action"] != "MOVE_TO_ADJACENT_LOCATION":
            return
        room, direction, step = event["location_id"], action["direction"], event["step"]
        if outcome["status"] == "success":
            self._set_door(room, direction, "open", step)
            self._set_door(event["arrived_at"], OPPOSITE[direction], "open", step)  # same door, other side
        elif outcome.get("reason") == "door_locked":
            self._set_door(room, direction, "locked", step)

    def visited(self):
        rooms = []
        for event in self.events:
            for room in [event["location_id"], event["arrived_at"]]:
                if room not in rooms:
                    rooms.append(room)
        return rooms

    def last_seen_at(self, location_id):
        for event in reversed(self.events):
            if event["location_id"] == location_id:
                return {
                    "step": event["step"],
                    "room": event["location_id"],
                    "observed": event["observed"],
                }
        return None
    def failed_actions(self):
        failures = []
        for event in self.events:
            if event["outcome"]["status"] == "failed":
                failures.append({
                    "step": event["step"],
                    "room": event["location_id"],
                    "action": event["action"],
                    "reason": event["outcome"].get("reason"),
                })
        return failures

    def get_start_information(self):
        """-> {"start": "L0", "route": ["L0", "L1", ...]}"""
        if not self.events:
            return {"start": None, "route": []}
        start = self.events[0]["location_id"]
        route = [start]
        for event in self.events:
            moved = event["action"]["action"] == "MOVE_TO_ADJACENT_LOCATION"
            worked = event["outcome"]["status"] == "success"
            if moved and worked:
                route.append(event["arrived_at"])
        return {"start": start, "route": route}

    # ------------------------------------------------------------- both layers
    def _known_exits(self, room, observation):
        """Directions we know have a doorway, from this observation and earlier EXPLOREs."""
        exits = set()
        for e in observation.get("exits", []):
            exits.add(e if isinstance(e, str) else e["direction"])
        for event in self.events:
            if event["location_id"] == room:
                exits.update(event["outcome"].get("glimpses", {}))
        return exits

    def get_context(self, current_observation):
        """-> {"prior": [...], "current_run": [...], "conflicts": [...], "unknowns": [...]}"""
        room = current_observation.get("location_id")
        prior = [{"id": exp["id"], "score": score, "action": exp["action"],
                  "outcome": exp["outcome"], "lesson": exp["lesson"]}
                 for exp, score in self.retrieve(current_observation)]
        current_run = [asdict(b) for b in self.beliefs
                       if b.location == room and b.persistence == "temporary"]

        conflicts = []
        for exp, score in self.retrieve(current_observation, k=len(self.prior)):
            direction = exp["action"].get("direction")
            history = self.door_history(room, direction)
            if direction is None or not history:
                continue
            now = history[-1]
            prior_worked = exp["outcome"] == "success"
            open_now = now.fact.endswith("open")
            if prior_worked != open_now:
                conflicts.append({
                    "about": f"door {direction} of {room}",
                    "prior_source": exp["id"],
                    "prior_says": f"{direction} was a {exp['outcome']} in {exp['environment']}",
                    "current_source": now.source,
                    "current_says": now.fact,
                    "trust": "current_run",
                })

        unknowns = []
        for direction in sorted(self._known_exits(room, current_observation)):
            if not self.door_history(room, direction):
                unknowns.append(f"whether door {direction} of {room} is open (never tried)")
        if not prior:
            unknowns.append("no relevant prior experience for this situation")
        return {"prior": prior, "current_run": current_run,
                "conflicts": conflicts, "unknowns": unknowns}

    def _make_lesson(self, fact, support, against, min_support):
        if len(support) < min_support:
            return None
        confidence = len(support) / (len(support) + len(against) + 1)
        return Belief(fact=fact, location=None, source="consolidation",
                      observed_at=max(e["last_seen"] for e in support),
                      confidence=round(confidence, 2), status="inferred",
                      kind="inferred", persistence="persistent",
                      supporting=[e["id"] for e in support],
                      counterexamples=[e["id"] for e in against])

    def consolidate(self, min_support=3):
        """Turn repeated prior experiences into cautious lessons, keeping the evidence."""
        # Lesson 1: which rooms have fridges, stoves, sinks or counters?
        cues = [e for e in self.prior if KITCHEN_CUES & set(e["situation"]["visible"])]
        kitchen = [e for e in cues if "kitchen" in e["tags"]]
        not_kitchen = [e for e in cues if "kitchen" not in e["tags"]]

        # Lesson 2: where was a cup with a saucer found?
        found = [e for e in self.prior
                 if "saucer" in e["situation"]["visible"]
                 or ("saucer" in e["lesson"] and "no saucer" not in e["lesson"])]
        dining = [e for e in found if e["situation"]["location_type"] == "dining_room"]
        elsewhere = [e for e in found if e["situation"]["location_type"] != "dining_room"]

        lessons = [
            self._make_lesson("a fridge, stove, sink or counter usually means a kitchen",
                              kitchen, not_kitchen, min_support),
            self._make_lesson("a cup next to a saucer is often in the dining room",
                              dining, elsewhere, min_support),
        ]
        lessons = [b for b in lessons if b is not None]
        self.beliefs = [b for b in self.beliefs if b.persistence != "persistent"] + lessons
        return lessons

    def save(self, path):
        Path(path).write_text(json.dumps({"events": self.events,
                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))


def load_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
