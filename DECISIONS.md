# Decisions

Copy this to `DECISIONS.md`. Add an entry for each important technical decision.

## Example: how to rank prior examples (Memory)
- Chose: a weighted overlap score on room type, visible objects and mission.
- Why: easy to explain, and the threshold is easy to tune.
- Considered and rejected: BM25, because 22 examples are too few to need it.

## <your decision>
- Chose:
- Why:
- Considered and rejected:

## Weights for retrieve
- Chose: room 0.4, objects 0.4, mission 0.2, threshold 0.35
- Why: a balanced option. If the room counts for too little, lessons from a completely different room can match just because they share an object.
- Considered and rejected: objects 0.6, room 0.2. It fixed one extra query ("lounge"), but it trusts objects too much when the rooms are different. Also mission 0.6, which returned irrelevant lessons for a garage.
- Known cost: a room with a different name ("lounge" for "living room") can be missed.
## Keep old door notes
- Chose: when a door changes, mark the old note "contradicted" and add a new one.
- Why: it keeps a record of what was true earlier and shows that the door changes.
- Considered and rejected: overwriting the old note, because the history and its sources would be lost.

## Confidence for general lessons
- Chose: support / (support + against + 1), with at least 3 supporting experiences.
- Why: easy to explain, and it never reaches 100% from a few examples.
- Considered and rejected: support / (support + against), because 4 out of 4 would give 100%.