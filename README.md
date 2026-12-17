# algo-dijkstra-blitz

[![Bounty](https://make.fun/badge/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2.svg)](https://make.fun/bounty/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2)
[![Rank](https://make.fun/badge/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2/Past-Tang/algo-dijkstra-blitz/rank.svg)](https://make.fun/bounty/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2)
[![Reward](https://make.fun/badge/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2/Past-Tang/algo-dijkstra-blitz/reward.svg)](https://make.fun/bounty/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2)

Exact single-pair shortest-path solver (`0 -> n - 1`) in pure Python 3.13 standard library for [Dijkstra Blitz: Fastest Exact Shortest Paths in Python](https://make.fun/bounty/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2).

## Overview

`main.py` reads the test case file from `MAKEFUN_INPUT_DIR` (default `/input`) and writes exact arbitrary-precision decimal shortest-path distances (or `-1` if unreachable) to `MAKEFUN_OUTPUT_DIR` (default `/output`).

## Key Optimizations

- **Minimal startup & zero cyclic-GC overhead**: imports only built-in C modules (`gc`, `os`, `_json`, `_heapq`) and disables cyclic GC for the single-shot run.
- **Zero-import C integer array parsing**: reads directly via unbuffered `readinto()` into a pre-bracketed `bytearray`, translates delimiters in a single C `bytes.translate` pass, decodes as `latin1` (`memcpy`), and parses directly with `_json.make_scanner` (with a `bytes.split()` fallback for non-standard whitespace).
- **13-bit packed edges & heap entries**: packs `(w * 8192 + v)` into single integers (exploiting CPython 3.13 PEP 659 `BINARY_OP_MULTIPLY_INT` / `BINARY_OP_ADD_INT`), so `nd = (entry - u) + edge` computes the exact packed next-state integer in one addition without tuple allocations or shifts, supporting exact distances far beyond `2^53`.
- **Structural fast paths**: skips trivial `n == 1`, `m == 0`, `deg_out(0) == 0`, and `deg_in(n - 1) == 0` cases before constructing adjacency lists; initializes zero-outdegree dead-end vertices (`v != 0, n - 1`) with `dist[v] = 0` so `nd < dist[v]` rejects them with zero inner-loop overhead.
- **Unrolled source + two-phase `limit` pruning**: relaxes node `0` directly with C `heapify`, checks stale heap entries via pointer identity (`entry is not dist[u]`), runs a branch-minimal Phase 1 until `n - 1` is first discovered, and switches to Phase 2 with zero-allocation `edge < limit - base` pruning and immediate stop once `entry >= limit`.

## License

MIT (`SPDX-License-Identifier: MIT`). See [LICENSE](LICENSE).
