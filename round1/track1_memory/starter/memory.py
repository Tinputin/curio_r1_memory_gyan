"""Track 1 starter. Loading, storage and the interface are done. The thinking is yours.

Replace every `raise NotImplementedError`. You may change anything, as long as the three
Round 2 functions (add_event, get_context, get_start_information) keep their inputs and outputs.
"""
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}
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
    def get_context(self, current_observation):
        """-> {"prior": [...], "current_run": [...], "conflicts": [...], "unknowns": [...]}
        unknowns: what memory has no evidence about (a curiosity signal)."""
        raise NotImplementedError

    def consolidate(self, min_support=3):
        """Turn repeated observations into a cautious lesson (a persistent Belief).
        Keep the supporting sources. A counterexample lowers confidence, it doesn't delete."""
        raise NotImplementedError

    def save(self, path):
        Path(path).write_text(json.dumps({"events": self.events,
                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))


def load_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
