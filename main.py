import gc
import os
import _json
from _heapq import heapify, heappop, heappush


class _ScanCtx:
    strict = False
    parse_float = float
    parse_int = int
    parse_constant = None
    object_hook = None
    object_pairs_hook = None
    parse_object = None
    parse_array = None
    parse_string = None
    memo = {}


_TRANS = bytes.maketrans(b" \n", b",,")
_SCAN = _json.make_scanner(_ScanCtx())


def _parse_input(path: str) -> list[int]:
    with open(path, "rb", buffering=0) as f:
        sz = os.fstat(f.fileno()).st_size
        buf = bytearray(sz + 1)
        buf[0] = 91  # '['
        mv = memoryview(buf)
        nread = f.readinto(mv[1:])
        while nread < sz:
            chunk = f.readinto(mv[1 + nread :])
            if not chunk:
                break
            nread += chunk

    if nread > 0 and buf[nread] == 10 and (nread == 1 or buf[nread - 1] != 13):
        buf[nread] = 93  # ']'
        try:
            s = buf.translate(_TRANS).decode("latin1")
            nums, end_idx = _SCAN(s, 0)
            if end_idx == len(s):
                return nums
        except Exception:
            pass
        buf[nread] = 10

    return list(map(int, bytes(mv[1 : 1 + nread]).split()))


def solve() -> None:
    gc.disable()
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    in_path = ""
    out_path = ""
    for fname in os.listdir(in_dir):
        if fname.endswith(".in"):
            in_path = f"{in_dir}/{fname}"
            out_path = f"{out_dir}/{fname[:-3]}.out"
            break

    nums = _parse_input(in_path)
    t = nums[0]
    pos = 1
    out: list[str] = []

    _heappop = heappop
    _heappush = heappush
    _heapify = heapify
    _zip = zip
    inf = 1 << 89

    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        end = pos + m * 3

        if n == 1:
            out.append("0")
            pos = end
            continue
        if m == 0:
            out.append("-1")
            pos = end
            continue

        target = n - 1
        us = nums[pos:end:3]
        if 0 not in us:
            out.append("-1")
            pos = end
            continue
        vs = nums[pos + 1 : end : 3]
        if target not in vs:
            out.append("-1")
            pos = end
            continue
        ws = nums[pos + 2 : end : 3]
        pos = end

        adj = [[] for _ in range(n)]
        for u, v, w in _zip(us, vs, ws):
            adj[u].append(w * 8192 + v)

        # Dead-end nodes (empty adj, v != 0, target) get dist[v] = 0 so nd >= v >= 1 never relaxes them.
        dist = [inf if a else 0 for a in adj]
        dist[0] = 0
        dist[target] = inf

        heap = []
        for edge in adj[0]:
            v = edge & 8191
            if edge < dist[v]:
                dist[v] = edge
                heap.append(edge)

        if dist[target] is not inf:
            limit = dist[target] - target
            heap = [e for e in heap if e < limit]
            if len(heap) > 1:
                _heapify(heap)
        else:
            if len(heap) > 1:
                _heapify(heap)
            limit = inf
            while heap:
                entry = _heappop(heap)
                u = entry & 8191
                if entry is not dist[u]:
                    continue
                base = entry - u
                for edge in adj[u]:
                    nd = base + edge
                    v = edge & 8191
                    if nd < dist[v]:
                        dist[v] = nd
                        _heappush(heap, nd)
                if dist[target] is not inf:
                    limit = dist[target] - target
                    break

        if limit is not inf:
            while heap:
                entry = _heappop(heap)
                if entry >= limit:
                    break
                u = entry & 8191
                if entry is not dist[u]:
                    continue
                base = entry - u
                rem = limit - base
                for edge in adj[u]:
                    if edge < rem:
                        nd = base + edge
                        v = edge & 8191
                        if nd < dist[v]:
                            dist[v] = nd
                            if v == target:
                                limit = nd - target
                                rem = limit - base
                            else:
                                _heappush(heap, nd)
            out.append(str(limit >> 13))
        else:
            out.append("-1")

    payload = ("\n".join(out) + "\n").encode("ascii")
    try:
        with open(out_path, "wb", buffering=0) as f:
            f.write(payload)
    except FileNotFoundError:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "wb", buffering=0) as f:
            f.write(payload)


solve()
