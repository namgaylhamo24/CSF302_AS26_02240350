import json
import os
import random
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
INF = float("inf")

SAMPLE_ACTIVITIES = """# start finish   (11 activities)
1 4
3 5
0 6
5 7
3 9
5 9
6 10
8 11
8 12
2 14
12 16
"""


# ------------------------------------------------------------------ reading
def num(x):
    v = float(x)
    return int(v) if v == int(v) else v


def read_activities(path):
    acts = []
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.split("#")[0]
            for ch in "(),":
                line = line.replace(ch, " ")
            parts = line.split()
            if not parts:
                continue
            if len(parts) != 2:
                raise ValueError(f"{path}, line {lineno}: expected 'start finish'")
            s, fin = num(parts[0]), num(parts[1])
            if fin <= s:
                raise ValueError(f"{path}, line {lineno}: finish must be after start")
            acts.append((s, fin))
    return acts


# ------------------------------------------------------------------ activity selection
def select_earliest_finish(acts):
    """Classic greedy: sort by finish time, take every activity that starts after the last chosen one ends."""
    chosen, last = [], -INF
    for a in sorted(acts, key=lambda a: (a[1], a[0])):
        if a[0] >= last:
            chosen.append(a)
            last = a[1]
    return chosen


RULES = {
    "earliest finish": lambda a: (a[1], a[0]),
    "earliest start": lambda a: (a[0], a[1]),
    "shortest duration": lambda a: (a[1] - a[0], a[0]),
}


def greedy_select(acts, key):
    """Generic greedy: go through the activities in the order given by `key`, take an activity if it
    does not overlap any activity already taken."""
    chosen = []
    for a in sorted(acts, key=key):
        if all(a[0] >= c[1] or c[0] >= a[1] for c in chosen):
            chosen.append(a)
    return sorted(chosen)


def brute_optimum(acts):
    """Exhaustive search for the largest set of pairwise compatible activities (n <= ~12)."""
    acts = sorted(acts)
    n = len(acts)

    def f(i, end):
        if i == n:
            return 0
        best = f(i + 1, end)
        if acts[i][0] >= end:
            best = max(best, 1 + f(i + 1, acts[i][1]))
        return best

    return f(0, -INF)


def random_instance(rng, n, tmax=20, lmax=12):
    out = []
    for _ in range(n):
        s = rng.randrange(tmax)
        out.append((s, s + rng.randint(1, lmax)))
    return out


def shrink(acts, key):
    """Remove activities one at a time while the rule is still strictly worse than earliest finish."""
    cur = list(acts)
    changed = True
    while changed:
        changed = False
        for i in range(len(cur)):
            cand = cur[:i] + cur[i + 1:]
            if cand and len(greedy_select(cand, key)) < len(select_earliest_finish(cand)):
                cur, changed = cand, True
                break
    return sorted(cur)


def find_counterexample(rule, rng):
    key = RULES[rule]
    for n in range(3, 9):
        for _ in range(20000):
            acts = random_instance(rng, n)
            if len(greedy_select(acts, key)) < len(select_earliest_finish(acts)):
                return shrink(acts, key)
    return None


# ------------------------------------------------------------------ knapsack
def fractional_knapsack(items, W):
    """items = [(value, weight)].  Highest value/weight first; the last item may be taken partly.
    Exact arithmetic with Fractions."""
    order = sorted(range(len(items)), key=lambda i: Fraction(items[i][0], items[i][1]), reverse=True)
    total, remaining, taken = Fraction(0), W, []
    for i in order:
        if remaining <= 0:
            break
        v, w = items[i]
        take = min(w, remaining)
        frac = Fraction(take, w)
        total += v * frac
        remaining -= take
        taken.append((i, frac))
    return total, taken


def knapsack_greedy01(items, W):
    """Same rule for 0/1 knapsack: ratio order, take an item only if it fits entirely."""
    order = sorted(range(len(items)), key=lambda i: items[i][0] / items[i][1], reverse=True)
    total, rem, chosen = 0, W, []
    for i in order:
        v, w = items[i]
        if w <= rem:
            chosen.append(i)
            total += v
            rem -= w
    return total, chosen


def knapsack_dp(items, W):
    dp = [0] * (W + 1)
    for v, w in items:
        for c in range(W, w - 1, -1):
            if dp[c - w] + v > dp[c]:
                dp[c] = dp[c - w] + v
    return dp[W]


def fractional_by_unit_pieces_dp(items, W):
    """Independent check of fractional knapsack: cut every item into w unit-weight pieces worth v/w
    each and solve the resulting 0/1 knapsack by dynamic programming (all weights are 1)."""
    pieces = []
    for v, w in items:
        pieces += [Fraction(v, w)] * w
    dp = [Fraction(0)] * (W + 1)
    for val in pieces:
        for c in range(W, 0, -1):
            if dp[c - 1] + val > dp[c]:
                dp[c] = dp[c - 1] + val
    return dp[W]


def gen_uniform(rng):
    n = rng.randint(2, 10)
    items = [(rng.randint(1, 50), rng.randint(1, 30)) for _ in range(n)]
    W = rng.randint(1, sum(w for _, w in items))
    return items, W


def gen_trap(rng):
    """A few light items with a high ratio plus one heavy item of lower ratio that fills the knapsack."""
    W = rng.randint(20, 100)
    items = []
    for _ in range(rng.randint(1, 3)):
        w = rng.randint(1, 3)
        items.append((2 * w + rng.randint(0, 1), w))
    items.append((W + rng.randint(0, 3), W))
    rng.shuffle(items)
    return items, W


def worst_ratio(gen, rng, trials):
    worst = {"ratio": 1.0}
    not_opt = 0
    min_mod = 1.0
    for _ in range(trials):
        items, W = gen(rng)
        opt = knapsack_dp(items, W)
        if opt == 0:
            continue
        g, _ = knapsack_greedy01(items, W)
        fit = [v for v, w in items if w <= W]
        mod = max(g, max(fit) if fit else 0)
        assert mod * 2 >= opt, "modified greedy must reach at least half of the optimum"
        min_mod = min(min_mod, mod / opt)
        if g < opt:
            not_opt += 1
        if g / opt < worst["ratio"]:
            worst = {"ratio": g / opt, "greedy": g, "optimal": opt, "W": W, "items": items}
    return worst, not_opt, min_mod


def main():
    args = [os.path.abspath(a) for a in sys.argv[1:]]      # resolve before changing folder
    os.chdir(HERE)
    if not os.path.exists("activities.txt"):
        with open("activities.txt", "w", encoding="utf-8") as f:
            f.write(SAMPLE_ACTIVITIES)
    results = {}

    # ---------------------------------------------------------- part 1
    path = args[0] if args else os.path.join(HERE, "activities.txt")
    acts = read_activities(path)
    print(f"=== Part 1: activity selection (earliest finish) on {os.path.basename(path)} ===")
    print(f"{len(acts)} activities read: {acts}")
    sel = select_earliest_finish(acts)
    print(f"Selected {len(sel)} activities:")
    for s, f in sel:
        print(f"  [{s}, {f})")
    assert len(sel) == brute_optimum(acts) if len(acts) <= 14 else True
    results["part1"] = {"file": os.path.basename(path), "activities": acts, "selected": sel}

    # ---------------------------------------------------------- part 2
    print("\n=== Part 2: other greedy rules on the same input ===")
    for rule, key in RULES.items():
        r = greedy_select(acts, key)
        print(f"  {rule:18s}: {len(r)} activities {r}")

    rng = random.Random(7)
    ok = 0
    for _ in range(3000):                                   # earliest finish is optimal (check)
        a = random_instance(rng, rng.randint(1, 10))
        assert len(select_earliest_finish(a)) == brute_optimum(a)
        for key in RULES.values():
            assert len(greedy_select(a, key)) <= brute_optimum(a)
        ok += 1
    print(f"\nChecked on {ok} random instances (1-10 activities): earliest finish always equals the "
          "exhaustive optimum, and no rule ever beats it.")

    results["counterexamples"] = {}
    for rule in ("earliest start", "shortest duration"):
        ce = find_counterexample(rule, random.Random(11))
        ef = select_earliest_finish(ce)
        other = greedy_select(ce, RULES[rule])
        print(f"\nCounterexample for '{rule}' (found by random search, then shrunk):")
        print(f"  activities      : {ce}")
        print(f"  earliest finish : {len(ef)} -> {ef}")
        print(f"  {rule:16s}: {len(other)} -> {other}")
        results["counterexamples"][rule] = {"activities": ce, "earliest_finish": ef, "rule_result": other}

    print("\nHow often does each rule lose? (10,000 random instances of 8 activities)")
    freq = {}
    for rule, key in RULES.items():
        rr = random.Random(3)
        lose = 0
        for _ in range(10000):
            a = random_instance(rr, 8)
            if len(greedy_select(a, key)) < len(select_earliest_finish(a)):
                lose += 1
        freq[rule] = lose
        print(f"  {rule:18s}: smaller than earliest finish in {lose} of 10000 ({lose / 100:.1f}%)")
    results["loss_frequency_10000"] = freq

    # ---------------------------------------------------------- part 3
    print("\n=== Part 3: fractional knapsack ===")
    items = [(60, 10), (100, 20), (120, 30)]
    W = 50
    total, taken = fractional_knapsack(items, W)
    print(f"items (value, weight) = {items}, capacity {W}")
    for i, frac in taken:
        print(f"  item {i + 1} {items[i]} ratio {items[i][0] / items[i][1]:.2f}: take fraction {frac}")
    print(f"  fractional optimum = {float(total):g}")
    rr = random.Random(5)
    for _ in range(300):
        its = [(rr.randint(1, 20), rr.randint(1, 8)) for _ in range(rr.randint(1, 6))]
        Wc = rr.randint(1, sum(w for _, w in its))
        t, _ = fractional_knapsack(its, Wc)
        assert t == fractional_by_unit_pieces_dp(its, Wc)
        assert t >= knapsack_dp(its, Wc)
    print("  verified against an independent DP on unit-weight pieces (300 random instances); "
          "also always >= the 0/1 optimum.")
    results["fractional_example"] = {"items": items, "W": W, "value": float(total)}

    # ---------------------------------------------------------- part 4
    print("\n=== Part 4: the same greedy rule on 0/1 knapsack ===")
    g, chosen = knapsack_greedy01(items, W)
    opt = knapsack_dp(items, W)
    print(f"same example: greedy 0/1 = {g} (items {[c + 1 for c in chosen]}), DP optimum = {opt}, "
          f"ratio = {g / opt:.3f}")
    results["example_01"] = {"greedy": g, "optimal": opt}

    rng = random.Random(2026)
    res = {}
    for name, gen, trials in (("uniform random", gen_uniform, 50000), ("heavy-item trap", gen_trap, 50000)):
        worst, not_opt, min_mod = worst_ratio(gen, rng, trials)
        res[name] = {"trials": trials, "greedy_not_optimal": not_opt, "worst": worst, "min_modified_ratio": min_mod}
        print(f"\n{name}: {trials} random instances, greedy not optimal in {not_opt} "
              f"({100 * not_opt / trials:.1f}%)")
        print(f"  worst ratio greedy/optimal = {worst['ratio']:.4f}  "
              f"(greedy {worst['greedy']}, optimal {worst['optimal']}, W = {worst['W']})")
        print(f"  items (value, weight) = {worst['items']}")
        print(f"  best-of(greedy, single best item) ratio never below {min_mod:.4f}")
    results["knapsack_random"] = res

    print("\nWorst case in general: items (value 2, weight 1) and (value W, weight W), capacity W.")
    for W2 in (10, 100, 1000):
        its = [(2, 1), (W2, W2)]
        g2, _ = knapsack_greedy01(its, W2)
        print(f"  W = {W2:5d}: greedy = {g2}, optimal = {knapsack_dp(its, W2)}, ratio = {g2 / knapsack_dp(its, W2):.4f}")

    json.dump(results, open("q1_results.json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()