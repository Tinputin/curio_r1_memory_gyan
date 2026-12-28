# Curio Round 1: Agent Memory

Gyan, Track 1

## What I built

A memory for a robot exploring a house. It keeps two sources of information apart:

| Layer | What it holds | Where it is stored |
|---|---|---|
| Prior experience | 22 lessons from earlier places | `self.prior`, loaded from `prior_experiences.json` |
| Current run | What happened in this house | `self.events` (the raw log) and `self.beliefs` (notes made from it) |

I keep them separate because a past experience is not necessarily true in this run. If a door was open the last five times, that does not mean it will be open the sixth time.

When the two disagree, `get_context` returns both with their sources and trusts the current run. In demo 4, `exp_001` says going north worked, but step 4 of this run found the north door of L1 locked.

## How it works

**Ranking a match.** Each old lesson gets a score:

`0.4 x room + 0.4 x objects + 0.2 x mission`

Room is 1 if the room types are the same and 0 if not. Objects and mission are the number of shared items divided by the number of different items in total. Anything below 0.35 is dropped, and the best three are returned. I chose equal weights for room and objects because if the room counts for too little, lessons from a completely different room can match just because they share an object.

**Changing doors.** Each move is evidence about a door. If the result agrees with the last note, it is added as support. If it disagrees, the old note is marked `contradicted` and a new one is added. I keep the old note because it is a record of what was true earlier in the run.

In the door-changes run, the north door of L1 was:

| Step | State | What happened to the note |
|---|---|---|
| 2 | locked | first note |
| 6 | open | replaced the step 2 note |
| 8 | open | supports step 6 (same door, crossed from the other side) |
| 9 | locked | replaced the step 6 note, and is the current belief |

**Lessons.** `consolidate` turns at least three supporting experiences into one cautious lesson, with confidence = support / (support + against + 1). "A cup next to a saucer is often in the dining room" has 3 for and 2 against, so its confidence is 0.5. The two lesson topics are written into the code by hand. The program weighs the evidence but does not discover new topics.

## Results

All eight required demos run and give the expected output. A query counts as correct if the right lesson is in the top three, or if nothing is returned when nothing fits. A door story counts as correct if the whole history matches. The numbers come from `round1/track1_memory/tests/evaluate.py`.

| Test | Supplied cases | Extra cases |
|---|---|---|
| Retrieval | 5/5 | 5/7 |
| Door histories | 1/1 | 3/4 |

I wrote two of the extra cases myself ("stove in a study" and "open, locked, open, locked"). The other nine were suggested by Claude.

## Ablation

| Version | Supplied queries | Extra queries |
|---|---|---|
| Full system | 5/5 | 5/7 |
| No threshold | 4/5 | 5/7 |
| No glimpses | 4/5 | 5/7 |

**Threshold.** Without it, the garage, garden and bathroom queries return irrelevant lessons. But the lounge and stove queries start to pass, because their correct lessons scored below 0.35. The total on the extra cases does not change, so the threshold is a trade-off and not a pure gain.

**Glimpses.** Without objects seen through doorways, q2 fails because the robot cannot use the fridge and stove it saw to the west. The extra score does not change because none of my extra queries include glimpses. They cannot show whether glimpses help.

## Three failures

**1. Stove in a study (not fixed)**
- Input: a study, a stove is visible, the mission is "find shelf".
- It returned: `exp_008`, a lesson about a study.
- It should have returned: `exp_022`, which says a stove is a sign of a kitchen.
- Why: I would expect to find a shelf in a study, and a stove there is strange. The code does not notice that anything is strange. It only adds up points. The matching room name gave `exp_008` 0.4, which is already above the 0.35 threshold, while the stove gave `exp_022` only 0.13.

**2. Lounge (not fixed)**
- Input: a lounge, a sofa is visible, the mission is "find cup next to saucer".
- It returned: `exp_020` and `exp_021`.
- It should have included: `exp_006`, about a cup on a living room sofa.
- Why: room names must match exactly, so "lounge" gets 0 for room. `exp_006` scored 0.33, just under the threshold.

**3. Door locked from the other side (not fixed)**
- Input: the robot goes north from A to B, then finds the same door locked when it tries to go back south.
- It said: the door north of A is still open.
- It should have said: open, then locked.
- Why: a successful move updates both sides of a door, but a locked door only updates the side the robot tried. The robot does not know from that event which room is on the other side.

## What I would try next

I would stop a room name from being enough on its own. Matching the room name should not be the only criterion. There should be some other matching feature too, because the room name alone gives enough points for a match, as in the stove test.

I would then rerun all the tests to check that the fix does not break the queries that already pass.
