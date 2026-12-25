# Exact Set Cover Benchmark (Python)

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/Liamabukcubung22/set-cover-1efc1918-20261225/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/Liamabukcubung22/set-cover-1efc1918-20261225/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Entry for the make.fun bounty `u-luna-dev-exact-set-cover-benchmark-python-1efc1918`.

`main.py` (Python standard library only) reads from stdin: `T` test cases;
each case gives `U M` followed by `M` lines `k` plus `k` element indices.
For each case it prints the minimum number of subsets whose union is the
whole universe, or `-1` when no cover exists.

Approach: integer bitmasks, duplicate/dominated-set removal, essential
elements, a greedy upper bound, and exact branch-and-bound branching on the
uncovered element with the fewest covering sets, pruned by ceil/packing
lower bounds and memoisation on the uncovered mask.

Run: `python3 main.py < input.txt`
