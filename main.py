import os
from heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    it = list(map(int, data.split()))
    n, m, q = it[0], it[1], it[2]
    ans = ["-1"] * q
    qbase = 3 + 3 * m
    if m == 0:
        for i, (s, t) in enumerate(zip(it[3::2], it[4::2])):
            if s == t:
                ans[i] = "0"
        return "\n".join(ans) + "\n"

    # Group queries by source, and inside a source by target, so each
    # distinct source costs one Dijkstra run and repeated pairs are free.
    groups = {}
    for i, (s, t) in enumerate(zip(it[qbase::2], it[qbase + 1::2])):
        g = groups.get(s)
        if g is None:
            groups[s] = {t: [i]}
        else:
            lst = g.get(t)
            if lst is None:
                g[t] = [i]
            else:
                lst.append(i)

    # Few distinct pairs on a large graph (e.g. tens of thousands of
    # queries repeating a handful of pairs): a bidirectional search per
    # pair explores two small balls instead of a whole source reach, so
    # build the reverse adjacency too and answer pair by pair.
    distinct = sum(len(g) for g in groups.values())
    bidir = distinct <= 64 and n >= 1000
    adj = [[] for _ in range(n)]
    if bidir:
        radj = [[] for _ in range(n)]
        for u, v, w in zip(it[3:qbase:3], it[4:qbase:3], it[5:qbase:3]):
            adj[u].append((v, w))
            radj[v].append((u, w))
        push = heappush
        pop = heappop
        for s, targets in groups.items():
            for t, idxs in targets.items():
                if s == t:
                    best = 0
                else:
                    df = {s: 0}
                    db = {t: 0}
                    hf = [s]
                    hb = [t]
                    best = INF
                    while hf and hb:
                        while hf and (hf[0] >> 15) != df.get(hf[0] & 32767):
                            pop(hf)
                        while hb and (hb[0] >> 15) != db.get(hb[0] & 32767):
                            pop(hb)
                        if not hf or not hb:
                            break
                        if (hf[0] >> 15) + (hb[0] >> 15) >= best:
                            break
                        if (hf[0] >> 15) <= (hb[0] >> 15):
                            key = pop(hf)
                            d = key >> 15
                            u = key & 32767
                            du = db.get(u)
                            if du is not None and d + du < best:
                                best = d + du
                            for v, w in adj[u]:
                                nd = d + w
                                if nd < df.get(v, INF):
                                    df[v] = nd
                                    push(hf, (nd << 15) | v)
                                    dv = db.get(v)
                                    if dv is not None and nd + dv < best:
                                        best = nd + dv
                        else:
                            key = pop(hb)
                            d = key >> 15
                            u = key & 32767
                            du = df.get(u)
                            if du is not None and d + du < best:
                                best = d + du
                            for v, w in radj[u]:
                                nd = d + w
                                if nd < db.get(v, INF):
                                    db[v] = nd
                                    push(hb, (nd << 15) | v)
                                    dv = df.get(v)
                                    if dv is not None and nd + dv < best:
                                        best = nd + dv
                if best != INF:
                    text = str(best)
                    for i in idxs:
                        ans[i] = text
        return "\n".join(ans) + "\n"
    for u, v, w in zip(it[3:qbase:3], it[4:qbase:3], it[5:qbase:3]):
        adj[u].append((v, w))

    # With many sources a fresh [INF] * n per source costs more than the
    # searches themselves (the reach bound caps total touched nodes), so
    # reuse one dist array and reset only the nodes a search touched.
    reuse = len(groups) > 20
    dist = [INF] * n if reuse else None
    is_target = bytearray(n)

    # Tiny weights mean many equal distances: bucket Dijkstra (one heap
    # entry per distinct distance, not per node) then beats a binary
    # heap by a wide margin. Sampling first avoids paying a full max()
    # scan on the usual huge-weight graphs; the exact max is checked
    # before bucket mode is trusted. With many sources each search is
    # tiny and the plain heap wins, so bucket mode needs few sources.
    dial = False
    if not reuse:
        step = m // 64 or 1
        for k in range(0, m, step):
            if it[5 + 3 * k] > 128:
                break
        else:
            dial = max(it[5:qbase:3]) <= 128

    push = heappush
    pop = heappop
    for s, targets in groups.items():
        if len(targets) == 1 and s in targets:
            for i in targets[s]:
                ans[i] = "0"
            continue
        # Stopping once every target is settled only pays when there are
        # few targets; with thousands asked, the last one settles near
        # the end anyway and checking every pop costs more than it saves.
        track = len(targets) <= 256
        if track:
            for t in targets:
                is_target[t] = 1
            remaining = len(targets)
        if not reuse:
            dist = [INF] * n
            touched = None
        else:
            touched = [s]
        dist[s] = 0
        if dial:
            buckets = {0: [s]}
            heap = [0]
            while heap:
                d = pop(heap)
                bucket = buckets.pop(d, None)
                if bucket is None:
                    continue
                j = 0
                while j < len(bucket):
                    u = bucket[j]
                    j += 1
                    if dist[u] != d:
                        continue
                    if track and is_target[u]:
                        remaining -= 1
                        if remaining == 0:
                            heap = []
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            if nd == d:
                                bucket.append(v)
                            else:
                                b = buckets.get(nd)
                                if b is None:
                                    buckets[nd] = [v]
                                    push(heap, nd)
                                else:
                                    b.append(v)
        else:
            # Heap entries pack (distance, node) into one int (nodes are
            # below 2**15): int compares beat tuple compares in heapq.
            heap = [s]
            while heap:
                key = pop(heap)
                d = key >> 15
                u = key & 32767
                if d != dist[u]:
                    continue
                if track and is_target[u]:
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if touched is not None and dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, (nd << 15) | v)
        for t, idxs in targets.items():
            if track:
                is_target[t] = 0
            dt = dist[t]
            if dt != INF:
                text = str(dt)
                for i in idxs:
                    ans[i] = text
        if touched is not None:
            for u in touched:
                dist[u] = INF
    return "\n".join(ans) + "\n"


def main():
    names = os.listdir("/input")
    name = names[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    result = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
