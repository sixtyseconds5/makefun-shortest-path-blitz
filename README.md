# makefun-shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Sixtyseconds5/makefun-shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Sixtyseconds5/makefun-shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Exact shortest-path solver for directed graphs with non-negative integer
weights in one Python 3.13 file (standard library only), built for
make.fun's "Shortest Path Blitz: Fastest Solver Wins" bounty. It reads the
case from the only file in `/input` (`N M Q`, then `M` edges `u v w`, then
`Q` queries `s t`) and writes one answer per query to `/output`: the least
total weight of a directed path from `s` to `t`, or `-1` when `t` is
unreachable. Answers are exact integers, however large.

Queries are grouped by source and by target, so each distinct source costs
one Dijkstra run and repeated pairs are free. The solver adapts to the
case shape: heap entries pack `(distance, node)` into a single int; tiny
weights switch to bucket Dijkstra (one heap entry per distinct distance,
not per node); many sources reuse one distance array and reset only the
nodes a search touched instead of allocating a fresh array per source;
few distinct pairs on a large graph are answered with bidirectional
Dijkstra per pair; and a search stops once every target it owes is
settled when there are only a few of them.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=bny55a6b&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
