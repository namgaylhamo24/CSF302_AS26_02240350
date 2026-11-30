import heapq
import json
import os
import random
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
INF = float("inf")

# CLRS Figure 24.6: s=0, t=1, y=2, x=3, z=4
SAMPLE_GRAPH = """# V E
5 10
# u v w
0 1 10
0 2 5
1 3 1
1 2 2
2 1 3
2 3 9
2 4 2
3 4 4
4 0 7
4 3 6
"""

NEGATIVE_GRAPH = """# a graph with ONE negative edge (2 -> 1 has weight -3)
3 3
0 1 4
0 2 5
2 1 -3
"""


def num(x):
    v = float(x)
    return int(v) if v == int(v) else v


def read_graph(path):
    n = m = None
    edges = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.split("#")[0].replace(",", " ").split()
            if not parts:
                continue
            if n is None:
                n, m = int(parts[0]), int(parts[1])
                continue
            u, v, w = int(parts[0]), int(parts[1]), num(parts[2])
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError(f"vertex out of range in edge {parts}")
            edges.append((u, v, w))
    if m is not None and m != len(edges):
        print(f"warning: header says {m} edges but {len(edges)} were read")
    return n, edges


def build_adj(n, edges, directed=True):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        if not directed:
            adj[v].append((u, w))
    return adj


# ------------------------------------------------------------------ shortest paths
def dijkstra(n, adj, s):
    """Textbook Dijkstra with a binary heap (heapq).  A vertex is final when it is popped; edges into
    final vertices are never relaxed.  Correct only for non-negative weights."""
    dist = [INF] * n
    parent = [-1] * n
    done = [False] * n
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        d, u = heapq.heappop(heap)
        if done[u]:
            continue
        done[u] = True
        for v, w in adj[u]:
            if done[v]:
                continue
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, parent


def bellman_ford(n, edges, s):
    dist = [INF] * n
    dist[s] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break
    neg_cycle = any(dist[u] + w < dist[v] for u, v, w in edges)
    return dist, neg_cycle


def path_to(parent, s, v):
    p = []
    while v != -1:
        p.append(v)
        if v == s:
            break
        v = parent[v]
    return list(reversed(p))


def print_shortest_paths(n, edges, s):
    if any(w < 0 for _, _, w in edges):
        print("warning: negative edge weights present - Dijkstra's answers may be wrong")
    dist, parent = dijkstra(n, build_adj(n, edges), s)
    print(f"Shortest paths from source {s}:")
    print("  vertex  distance  path")
    for v in range(n):
        if dist[v] == INF:
            print(f"  {v:>6}  {'inf':>8}  unreachable")
        else:
            print(f"  {v:>6}  {dist[v]:>8}  {' -> '.join(map(str, path_to(parent, s, v)))}")
    return dist, parent


# ------------------------------------------------------------------ MST
def kruskal(n, edges):
    """Sort the edges, add an edge when it joins two different components (union-find with path
    halving and union by rank).  Returns (tree edges, total weight, number of edges examined)."""
    parent = list(range(n))
    rank = [0] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    tree, total, examined = [], 0, 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        examined += 1
        ru, rv = find(u), find(v)
        if ru != rv:
            if rank[ru] < rank[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            if rank[ru] == rank[rv]:
                rank[ru] += 1
            tree.append((u, v, w))
            total += w
            if len(tree) == n - 1:
                break
    return tree, total, examined


def prim(n, adj, s=0):
    """Prim with a binary heap (lazy deletion: stale entries are skipped when popped)."""
    in_tree = [False] * n
    in_tree[s] = True
    heap = [(w, v, s) for v, w in adj[s]]
    heapq.heapify(heap)
    tree, total = [], 0
    while heap and len(tree) < n - 1:
        w, v, u = heapq.heappop(heap)
        if in_tree[v]:
            continue
        in_tree[v] = True
        tree.append((u, v, w))
        total += w
        for x, wx in adj[v]:
            if not in_tree[x]:
                heapq.heappush(heap, (wx, x, v))
    return tree, total


def prim_array_total(n, adj, s=0):
    """EXTRA (not required): the O(V^2) array version of Prim (scan an array for the cheapest
    vertex each time), the textbook choice for dense graphs.  Returns only the MST weight."""
    key = [INF] * n
    key[s] = 0
    in_tree = [False] * n
    remaining = list(range(n))
    kg = key.__getitem__
    total = 0
    while remaining:
        u = min(remaining, key=kg)
        remaining.remove(u)
        in_tree[u] = True
        total += key[u]
        for v, w in adj[u]:
            if not in_tree[v] and w < key[v]:
                key[v] = w
    return total


def tree_ok(n, tree):
    """The edges form a spanning tree: n-1 edges, no cycle, connected."""
    if len(tree) != n - 1:
        return False
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v, _ in tree:
        ru, rv = find(u), find(v)
        if ru == rv:
            return False
        parent[ru] = rv
    return True


def random_connected_graph(rng, n, m, wmax):
    """Random undirected connected graph with n vertices and m edges (no loops, no repeated pair)."""
    m = min(m, n * (n - 1) // 2)
    seen = set()
    edges = []
    for v in range(1, n):                       # random spanning tree guarantees connectivity
        u = rng.randrange(v)
        seen.add((u, v))
        edges.append((u, v, rng.randint(1, wmax)))
    while len(edges) < m:
        u, v = rng.randrange(n), rng.randrange(n)
        if u == v:
            continue
        if u > v:
            u, v = v, u
        if (u, v) in seen:
            continue
        seen.add((u, v))
        edges.append((u, v, rng.randint(1, wmax)))
    return edges


def brute_force_mst_weight(n, edges):
    from itertools import combinations
    best = INF
    for combo in combinations(edges, n - 1):
        if tree_ok(n, combo):
            best = min(best, sum(w for _, _, w in combo))
    return best


def median_time(f, reps=5):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        f()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts)


def main():
    args = [os.path.abspath(a) for a in sys.argv[1:]]
    os.chdir(HERE)
    for name, text in (("graph.txt", SAMPLE_GRAPH), ("graph_negative.txt", NEGATIVE_GRAPH)):
        if not os.path.exists(name):
            with open(name, "w", encoding="utf-8") as f:
                f.write(text)
    results = {}

    # ---------------------------------------------------------- part 1
    gpath = args[0] if args else os.path.join(HERE, "graph.txt")
    src = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    n, edges = read_graph(gpath)
    print(f"=== Part 1: Dijkstra on {os.path.basename(gpath)} (V = {n}, E = {len(edges)}) ===")
    dist, parent = print_shortest_paths(n, edges, src)
    bf, _ = bellman_ford(n, edges, src)
    assert dist == bf or any(w < 0 for _, _, w in edges), "Dijkstra and Bellman-Ford disagree"
    results["part1"] = {"file": os.path.basename(gpath), "source": src, "dist": [d if d != INF else None for d in dist],
                        "paths": {v: path_to(parent, src, v) for v in range(n) if dist[v] != INF}}

    rng = random.Random(77)
    trials = 0
    for _ in range(500):
        nn = rng.randint(1, 30)
        mm = rng.randint(0, 4 * nn)
        es = [(rng.randrange(nn), rng.randrange(nn), rng.randint(0, 20)) for _ in range(mm)]
        s = rng.randrange(nn)
        d1, _ = dijkstra(nn, build_adj(nn, es), s)
        d2, neg = bellman_ford(nn, es, s)
        assert d1 == d2 and not neg
        trials += 1
    print(f"\nChecked: Dijkstra == Bellman-Ford on {trials} random directed graphs with non-negative weights "
          "(including unreachable vertices).")

    # ---------------------------------------------------------- part 2 / 3
    print("\n=== Part 2: Kruskal and Prim on the sample graph read as undirected ===")
    adj_u = build_adj(n, edges, directed=False)
    kt, kw, _ = kruskal(n, edges)
    pt, pw = prim(n, adj_u, 0)
    print(f"  Kruskal: total {kw}, edges {[(u, v, w) for u, v, w in kt]}")
    print(f"  Prim   : total {pw}, edges {[(u, v, w) for u, v, w in pt]}")
    assert kw == pw and tree_ok(n, kt) and tree_ok(n, pt)
    results["part2"] = {"kruskal_total": kw, "prim_total": pw}

    print("\n=== Part 3: verification on random connected graphs ===")
    rng = random.Random(2026)
    cnt = 0
    for _ in range(500):
        nn = rng.randint(2, 40)
        mm = rng.randint(nn - 1, min(nn * (nn - 1) // 2, 4 * nn))
        es = random_connected_graph(rng, nn, mm, 20)               # small weights -> many ties
        kt, kw, _ = kruskal(nn, es)
        pt, pw = prim(nn, build_adj(nn, es, directed=False), rng.randrange(nn))
        assert kw == pw, (nn, es, kw, pw)
        assert tree_ok(nn, kt) and tree_ok(nn, pt)
        assert sum(w for _, _, w in kt) == kw and sum(w for _, _, w in pt) == pw
        assert prim_array_total(nn, build_adj(nn, es, directed=False)) == kw
        cnt += 1
    print(f"  Kruskal total == Prim total (and both are spanning trees) on {cnt} random connected graphs "
          "with 2-40 vertices and many equal weights.")
    brute = 0
    for _ in range(200):
        nn = rng.randint(2, 6)
        mm = rng.randint(nn - 1, min(nn * (nn - 1) // 2, 10))
        es = random_connected_graph(rng, nn, mm, 9)
        assert kruskal(nn, es)[1] == brute_force_mst_weight(nn, es)
        brute += 1
    print(f"  Both also equal the exhaustive minimum over all spanning trees on {brute} tiny graphs (2-6 vertices).")
    results["mst_verification"] = {"random_graphs": cnt, "tiny_graphs_bruteforce": brute}

    # ---------------------------------------------------------- part 4
    print("\n=== Part 4: timing, V = 1000 (median of 5 runs) ===")
    V = 1000
    timing = []
    for label, E in (("sparse (E = 3V)", 3 * V), ("dense (E = V^2/4)", V * V // 4)):
        print(f"  {label}: generating a random connected graph with V = {V}, E = {E:,} ...", flush=True)
        es = random_connected_graph(random.Random(1000 + E), V, E, 1_000_000)
        print("    timing the algorithms (5 runs each; the dense graph takes the longest, please wait) ...", flush=True)
        kt, kw, examined = kruskal(V, es)
        adj = build_adj(V, es, directed=False)
        pt, pw = prim(V, adj, 0)
        assert kw == pw == prim_array_total(V, adj, 0) and tree_ok(V, kt) and tree_ok(V, pt)
        t_k = median_time(lambda: kruskal(V, es))
        t_p_full = median_time(lambda: prim(V, build_adj(V, es, directed=False), 0))
        t_p = median_time(lambda: prim(V, adj, 0))
        t_pa = median_time(lambda: prim_array_total(V, adj, 0), reps=3)
        t_adj = median_time(lambda: build_adj(V, es, directed=False))
        row = {"graph": label, "V": V, "E": len(es), "kruskal": t_k, "prim_incl_adj": t_p_full, "prim_heap_only": t_p,
               "prim_array_extra": t_pa, "adjacency_build": t_adj, "kruskal_examined": examined, "mst_weight": kw}
        timing.append(row)
        print(f"  {label}: V = {V}, E = {len(es):,}, MST weight {kw:,}")
        print(f"    Kruskal (sort + union-find)      : {t_k * 1000:9.2f} ms   (examined {examined:,} of {len(es):,} edges)")
        print(f"    Prim, binary heap (incl. adj.)   : {t_p_full * 1000:9.2f} ms")
        print(f"    Prim, binary heap (heap only)    : {t_p * 1000:9.2f} ms   (building adjacency lists alone: {t_adj * 1000:.2f} ms)")
        print(f"    [extra] Prim, O(V^2) array       : {t_pa * 1000:9.2f} ms")
    results["timing"] = timing

    # ---------------------------------------------------------- part 5
    print("\n=== Part 5: Dijkstra with a negative edge ===")
    nn, es = read_graph("graph_negative.txt")
    print(f"graph_negative.txt: {nn} vertices, edges (u, v, w) = {es}")
    d_dij, par = dijkstra(nn, build_adj(nn, es), 0)
    d_bf, neg = bellman_ford(nn, es, 0)
    print(f"  Dijkstra     : {d_dij}   path to 1: {' -> '.join(map(str, path_to(par, 0, 1)))}")
    print(f"  Bellman-Ford : {d_bf}   (negative cycle: {neg}); true shortest path to 1 is 0 -> 2 -> 1 = 5 + (-3) = 2")
    assert d_dij[1] == 4 and d_bf[1] == 2
    results["negative_example"] = {"edges": es, "dijkstra": d_dij, "bellman_ford": d_bf}

    rng = random.Random(9)
    wrong = tested = 0
    while tested < 10000:
        nn = rng.randint(3, 6)
        es = [(rng.randrange(nn), rng.randrange(nn), rng.randint(0, 9)) for _ in range(rng.randint(nn, 3 * nn))]
        i = rng.randrange(len(es))
        u, v, _ = es[i]
        es[i] = (u, v, -rng.randint(1, 5))                       # exactly one negative edge
        d2, neg = bellman_ford(nn, es, 0)
        if neg:
            continue                                             # shortest paths undefined
        d1, _ = dijkstra(nn, build_adj(nn, es), 0)
        tested += 1
        if d1 != d2:
            wrong += 1
    print(f"\n  Random test: {tested} small digraphs with exactly one negative edge (no negative cycle): "
          f"Dijkstra gave a wrong distance for at least one vertex in {wrong} ({100 * wrong / tested:.1f}%).")
    results["negative_random"] = {"tested": tested, "wrong": wrong}

    json.dump(results, open("q3_results.json", "w"), indent=1, default=str)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 4.2))
    labels = [r["graph"] for r in timing]
    series = [("Kruskal", "kruskal"), ("Prim (heap, incl. adjacency)", "prim_incl_adj"),
              ("Prim (heap only)", "prim_heap_only"), ("Prim O(V^2) array [extra]", "prim_array_extra")]
    width = 0.2
    for k, (lab, key) in enumerate(series):
        ax.bar([i + k * width for i in range(len(timing))], [r[key] * 1000 for r in timing], width, label=lab)
    ax.set_xticks([i + 1.5 * width for i in range(len(timing))])
    ax.set_xticklabels(labels)
    ax.set_yscale("log")
    ax.set_ylabel("time (ms, log scale)")
    ax.set_title("Q3: MST algorithms, V = 1000")
    ax.legend(fontsize=8)
    ax.grid(True, axis="y", which="both", alpha=.3)
    fig.tight_layout()
    fig.savefig("q3_mst_timing.png", dpi=150)


if __name__ == "__main__":
    main()