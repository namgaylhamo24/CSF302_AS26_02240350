import json
import os
import random
import time

HERE = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(2026)


# ------------------------------------------------------------------ quickselect
def quickselect_lists(a, k, rand=rng):
    """Randomised quickselect (0-based k) written with list comprehensions: three-way split around a
    random pivot, then continue in the one part that contains position k."""
    a = list(a)
    while True:
        p = a[rand.randrange(len(a))]
        lo = [x for x in a if x < p]
        if k < len(lo):
            a = lo
            continue
        n_eq = a.count(p)
        if k < len(lo) + n_eq:
            return p
        k -= len(lo) + n_eq
        a = [x for x in a if x > p]


def quickselect_inplace(a, k, rand=rng, counter=None):
    """In-place randomised quickselect with a three-way (Dutch national flag) partition."""
    a = list(a)
    lo, hi = 0, len(a) - 1
    while True:
        if lo == hi:
            return a[lo]
        if counter is not None:
            counter[0] += hi - lo + 1
        p = a[rand.randrange(lo, hi + 1)]
        lt, i, gt = lo, lo, hi
        while i <= gt:
            x = a[i]
            if x < p:
                a[lt], a[i] = x, a[lt]
                lt += 1
                i += 1
            elif x > p:
                a[i], a[gt] = a[gt], x
                gt -= 1
            else:
                i += 1
        if k < lt:
            hi = lt - 1
        elif k > gt:
            lo = gt + 1
        else:
            return p


def merge_sort(a):
    if len(a) <= 1:
        return a
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out, i, j = [], 0, 0
    nl, nr = len(left), len(right)
    while i < nl and j < nr:
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def best_time(f, reps):
    best = None
    for _ in range(reps):
        t0 = time.perf_counter()
        f()
        t = time.perf_counter() - t0
        best = t if best is None or t < best else best
    return best


# ------------------------------------------------------------------ number theory
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def strong_round(n, a, d, s):
    """One Miller-Rabin round with base a.  True = 'n passes' (n is prime or a is a strong liar)."""
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def miller_rabin(n, rounds=20, small_primes=True, rand=rng):
    """Randomised Miller-Rabin.  'False' is always right (composite).  'True' means probably prime:
    for a composite n each round is fooled by at most 1/4 of the bases, so the error is <= 4^-rounds.
    small_primes=False switches off the quick trial division by tiny primes (needed for the 561 test)."""
    if n < 2:
        return False
    if small_primes:
        for p in SMALL_PRIMES:
            if n % p == 0:
                return n == p
    elif n < 4:
        return n in (2, 3)
    elif n % 2 == 0:
        return False
    if n < 5:
        return True
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        a = rand.randrange(2, n - 1)                 # uniform in 2 .. n-2
        if not strong_round(n, a, d, s):
            return False
    return True


def is_prime_trial(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def main():
    os.chdir(HERE)
    results = {}

    # ================================================================= Part 1
    print("=== Part 1: randomised quickselect vs sorting (k = median) ===")
    r = random.Random(1)
    for _ in range(3000):                                    # correctness, many duplicates
        a = [r.randint(0, 10) for _ in range(r.randint(1, 60))]
        k = r.randrange(len(a))
        want = sorted(a)[k]
        assert quickselect_lists(a, k, r) == want and quickselect_inplace(a, k, r) == want
    for _ in range(200):                                     # correctness, distinct values
        a = r.sample(range(10_000), r.randint(1, 500))
        k = r.randrange(len(a))
        assert quickselect_lists(a, k, r) == quickselect_inplace(a, k, r) == sorted(a)[k]
    print("  Both quickselect versions == sorted(a)[k] on 3,200 random arrays (with and without duplicates).")

    cnt, tot_n = [0], 0
    for _ in range(40):
        a = [r.randrange(10**6) for _ in range(100_000)]
        quickselect_inplace(a, 50_000, r, cnt)
        tot_n += 100_000
    scanned = cnt[0] / tot_n
    print(f"  Elements scanned by the in-place version (median, n = 100,000, mean of 40 runs): {scanned:.2f} n "
          f"(the known expected value for the median is 2 + 2 ln 2 = {2 + 2 * 0.6931471805599453:.2f} n)")

    sizes = [10_000, 30_000, 100_000, 300_000, 1_000_000]
    rows = []
    print(f"\n  {'n':>9} {'select (lists)':>15} {'select (in place)':>18} {'sorted()[k]':>13} {'merge sort[k]':>14}")
    for n in sizes:
        data = [r.randrange(10**9) for _ in range(n)]
        k = n // 2
        want = sorted(data)[k]
        assert quickselect_lists(data, k, r) == want
        assert quickselect_inplace(data, k, r) == want
        assert merge_sort(data)[k] == want
        reps = 5 if n <= 100_000 else 3
        row = {"n": n,
               "quickselect_lists": best_time(lambda: quickselect_lists(data, k, r), reps),
               "quickselect_inplace": best_time(lambda: quickselect_inplace(data, k, r), reps),
               "sorted_index": best_time(lambda: sorted(data)[k], reps),
               "mergesort_index": best_time(lambda: merge_sort(data)[k], 2 if n >= 300_000 else reps)}
        rows.append(row)
        print(f"  {n:>9,} {row['quickselect_lists'] * 1000:>12.1f} ms {row['quickselect_inplace'] * 1000:>15.1f} ms "
              f"{row['sorted_index'] * 1000:>10.1f} ms {row['mergesort_index'] * 1000:>11.1f} ms", flush=True)
    results["quickselect"] = {"scanned_over_n": scanned, "timing": rows}

    # ================================================================= Part 2
    print("\n=== Part 2: Miller-Rabin vs trial division ===")
    # exhaustive agreement for small n (core test without the small-prime shortcut)
    for n in range(0, 20001):
        assert miller_rabin(n, 20, small_primes=True) == is_prime_trial(n), n
        if n >= 5:
            assert miller_rabin(n, 20, small_primes=False) == is_prime_trial(n), n
    print("  Agreement with trial division for every n in 0..20000 (with and without the small-prime shortcut).")

    def compare(numbers, label):
        out = []
        print(f"\n  {label}")
        print(f"  {'number':>14} {'trial division':>15} {'Miller-Rabin':>13} {'trial time':>12} {'MR time':>10}")
        for n in numbers:
            t0 = time.perf_counter()
            td = is_prime_trial(n)
            t_td = time.perf_counter() - t0
            reps = 200
            t0 = time.perf_counter()
            for _ in range(reps):
                mr = miller_rabin(n, 20)
            t_mr = (time.perf_counter() - t0) / reps
            assert td == mr, f"disagree on {n}"
            out.append({"n": n, "trial": td, "mr": mr, "t_trial": t_td, "t_mr": t_mr})
            print(f"  {n:>14} {'prime' if td else 'composite':>15} {'prime' if mr else 'composite':>13} "
                  f"{t_td * 1000:>9.3f} ms {t_mr * 1e6:>7.1f} us")
        return out

    r2 = random.Random(12)
    random_numbers = [r2.randrange(10**11, 10**12) for _ in range(20)]
    set_a = compare(random_numbers, "20 random 12-digit numbers (rounds = 20)")
    primes = []
    while len(primes) < 20:
        c = r2.randrange(10**11, 10**12) | 1
        if miller_rabin(c, 30):
            primes.append(c)
    set_b = compare(primes, "20 random 12-digit PRIMES (the worst case for trial division)")
    print(f"\n  Random numbers : {sum(x['mr'] for x in set_a)} of 20 were prime; "
          f"trial division total {sum(x['t_trial'] for x in set_a) * 1000:.1f} ms, "
          f"Miller-Rabin total {sum(x['t_mr'] for x in set_a) * 1000:.3f} ms")
    print(f"  Primes         : trial division total {sum(x['t_trial'] for x in set_b) * 1000:.1f} ms, "
          f"Miller-Rabin total {sum(x['t_mr'] for x in set_b) * 1000:.3f} ms "
          f"(about {sum(x['t_trial'] for x in set_b) / sum(x['t_mr'] for x in set_b):,.0f}x faster)")
    results["primality"] = {"random": set_a, "primes": set_b}

    # ================================================================= Part 3
    print("\n=== Part 3: one Miller-Rabin round on the Carmichael number 561 = 3 x 11 x 17 ===")
    n = 561
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    print(f"  n - 1 = 560 = 2^{s} x {d}")
    liars = [a for a in range(2, n - 1) if strong_round(n, a, d, s)]
    fermat = [a for a in range(2, n - 1) if pow(a, n - 1, n) == 1]
    p_exact = len(liars) / (n - 3)
    print(f"  Bases a in 2..559: {n - 3}.  Strong liars (a round says 'prime'): {len(liars)} -> exact probability {p_exact:.4f}")
    print(f"  Fermat test (a^560 mod 561 == 1) passes for {len(fermat)} bases -> {len(fermat) / (n - 3):.4f}")
    print(f"  Smallest strong liars: {liars[:10]}")
    r3 = random.Random(561)
    prime_answers = sum(miller_rabin(561, rounds=1, small_primes=False, rand=r3) for _ in range(1000))
    print(f"\n  1000 runs of Miller-Rabin with 1 round (no small-prime shortcut): answered 'prime' "
          f"{prime_answers} times ({prime_answers / 10:.1f}%), 'composite' {1000 - prime_answers} times")
    print(f"  Expected from the exact count: {1000 * p_exact:.1f} times; theoretical upper bound for any composite: 250")
    with_filter = sum(miller_rabin(561, rounds=1, small_primes=True, rand=r3) for _ in range(1000))
    print(f"  Same test WITH the usual small-prime shortcut: answered 'prime' {with_filter} times (3 divides 561)")

    sim = {}
    print("\n  More rounds (100,000 simulated tests each):")
    for k in (1, 2, 3, 4, 5):
        wrong = sum(miller_rabin(561, rounds=k, small_primes=False, rand=r3) for _ in range(100_000))
        sim[k] = wrong
        print(f"    rounds = {k}: 'prime' in {wrong:>6} of 100000 ({wrong / 1000:.3f}%)   exact p^k = {100 * p_exact ** k:.3f}%")
    results["carmichael"] = {"n": 561, "bases": n - 3, "strong_liars": len(liars), "exact_p": p_exact,
                             "fermat_passes": len(fermat), "observed_prime_1000": prime_answers,
                             "with_small_prime_shortcut": with_filter, "rounds_simulation": sim,
                             "smallest_liars": liars[:10]}

    json.dump(results, open("q4_results.json", "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    for key, lab, mk in (("quickselect_lists", "Quickselect (list comprehensions)", "o"),
                         ("quickselect_inplace", "Quickselect (in place)", "s"),
                         ("mergesort_index", "Merge sort (pure Python), then index", "d"),
                         ("sorted_index", "sorted() (built-in, C), then index", "x")):
        ax.plot([x["n"] for x in rows], [x[key] for x in rows], marker=mk, label=lab)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("time (s)")
    ax.set_title("Q4: k-th smallest, k = n/2")
    ax.grid(True, which="both", alpha=.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig("q4_quickselect.png", dpi=150)


if __name__ == "__main__":
    main()