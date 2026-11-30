import heapq
import json
import math
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))

ENGLISH = """Greedy algorithms build a solution one step at a time, and at every step they take whatever
choice looks best right now. They never go back to reconsider an earlier decision. This makes them
simple and fast, but it also means that a greedy rule must be proved correct before it can be trusted.
The usual proof is an exchange argument: take any optimal solution, and show that swapping its first
choice for the greedy choice cannot make it worse.

Activity selection is the classic example. Given a set of activities with start and finish times, we
want to schedule as many as possible in one room. Choosing the activity that finishes first leaves the
most room for the others, and this rule is always optimal. Choosing the activity that starts first, or
the one that is shortest, sounds just as sensible but fails on small inputs that are easy to find by
random testing.

Huffman coding is another greedy algorithm. It repeatedly merges the two least frequent symbols into a
new node, so rare characters end up deep in the tree with long codes while common characters stay near
the root with short codes. The result is a prefix code, which means that no code word is the beginning
of another one, and therefore a stream of bits can be decoded without any separators.

Dijkstra's algorithm and the algorithms of Prim and Kruskal follow the same pattern on graphs. Each of
them repeatedly takes the cheapest available edge or vertex, and each depends on a property of the
problem that makes the local choice safe. With a negative edge weight the property behind Dijkstra's
algorithm no longer holds, and the algorithm can return a wrong answer.
"""


class Node:
    __slots__ = ("freq", "char", "left", "right")

    def __init__(self, freq, char=None, left=None, right=None):
        self.freq, self.char, self.left, self.right = freq, char, left, right


def build_tree(freq):
    """Repeatedly merge the two least frequent nodes (priority queue).  The counter breaks ties so
    that nodes are never compared with each other."""
    heap = [(f, i, Node(f, ch)) for i, (ch, f) in enumerate(sorted(freq.items()))]
    heapq.heapify(heap)
    counter = len(heap)
    while len(heap) > 1:
        f1, _, a = heapq.heappop(heap)
        f2, _, b = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, counter, Node(f1 + f2, None, a, b)))
        counter += 1
    return heap[0][2]


def build_codes(root):
    if root.char is not None:                      # text with a single distinct character
        return {root.char: "0"}
    codes, stack = {}, [(root, "")]
    while stack:
        node, code = stack.pop()
        if node.char is not None:
            codes[node.char] = code
        else:
            stack.append((node.right, code + "1"))
            stack.append((node.left, code + "0"))
    return codes


def encode(text, codes):
    return "".join(codes[c] for c in text)


def decode(bits, root):
    if root.char is not None:
        return root.char * len(bits)
    out, node = [], root
    for b in bits:
        node = node.left if b == "0" else node.right
        if node.char is not None:
            out.append(node.char)
            node = root
    assert node is root, "bit string ended in the middle of a code word"
    return "".join(out)


def is_prefix_free(codes):
    cs = sorted(codes.values())
    return all(not cs[i + 1].startswith(cs[i]) for i in range(len(cs) - 1))


def entropy(freq):
    n = sum(freq.values())
    return -sum(f / n * math.log2(f / n) for f in freq.values())


def print_table(codes, freq):
    print("  symbol      freq   code")
    for ch in sorted(codes, key=lambda c: (len(codes[c]), -freq[c], c)):
        print(f"  {ch!r:<10} {freq[ch]:>6}   {codes[ch]}")


def analyse(path, show_table=True):
    text = open(path, encoding="utf-8").read()
    name = os.path.basename(path)
    if not text:
        print(f"{name}: empty file, skipped")
        return None
    freq = Counter(text)
    root = build_tree(freq)
    codes = build_codes(root)
    assert is_prefix_free(codes)
    bits = encode(text, codes)
    back = decode(bits, root)
    assert back == text, "decoded text differs from the original"
    assert len(bits) == sum(freq[c] * len(codes[c]) for c in freq)

    n = len(text)
    orig = 8 * n
    comp = len(bits)
    header = 16 * len(freq)               # estimate: 8 bits per symbol + 8 bits per code length
    H = entropy(freq)
    L = comp / n
    row = {"file": name, "chars": n, "distinct": len(freq), "original_bits": orig, "compressed_bits": comp,
           "ratio_orig_over_comp": orig / comp, "size_fraction": comp / orig, "saving_pct": 100 * (1 - comp / orig),
           "avg_code_length": L, "entropy": H, "header_bits_estimate": header,
           "ratio_with_header": orig / (comp + header), "max_code_length": max(len(c) for c in codes.values()),
           "decoded_equals_original": True, "first_bits": bits[:48],
           "codes": {repr(c): codes[c] for c in sorted(codes, key=lambda c: (len(codes[c]), -freq[c], c))},
           "freq": {repr(c): freq[c] for c in sorted(codes, key=lambda c: (len(codes[c]), -freq[c], c))}}
    print(f"\n=== {name}: {n} characters, {len(freq)} distinct symbols ===")
    if show_table:
        print_table(codes, freq)
    print(f"  first 48 bits of the encoding: {bits[:48]}")
    print(f"  decoded text equals original : True")
    print(f"  original   : {orig:,} bits (8 per character)")
    print(f"  compressed : {comp:,} bits  ->  {100 * comp / orig:.1f}% of the original size, "
          f"ratio {orig / comp:.2f} : 1, saving {100 * (1 - comp / orig):.1f}%")
    print(f"  average code length {L:.3f} bits/char; entropy {H:.3f} bits/char "
          f"(Huffman is guaranteed to lie in [H, H+1))")
    print(f"  with a simple header (about {header} bits for the code table): ratio {orig / (comp + header):.2f} : 1")
    assert H - 1e-9 <= L < H + 1
    return row


def ensure_samples():
    rng = random.Random(7)
    files = {
        "sample_english.txt": ENGLISH,
        "sample_dna.txt": "".join(rng.choice("ACGT") for _ in range(4000)),
        "sample_skewed.txt": "".join(rng.choices("abcd", weights=[70, 15, 10, 5], k=4000)),
    }
    for name, text in files.items():
        if not os.path.exists(name):
            with open(name, "w", encoding="utf-8") as f:
                f.write(text)
    if not os.path.exists("sample_code.txt"):              # a copy of this very program
        with open("sample_code.txt", "w", encoding="utf-8") as f:
            f.write(open(os.path.join(HERE, "lab7_q2_huffman.py"), encoding="utf-8").read())
    return ["sample_english.txt", "sample_code.txt", "sample_dna.txt", "sample_skewed.txt"]


def main():
    args = [os.path.abspath(a) for a in sys.argv[1:]]
    os.chdir(HERE)
    files = args if args else [os.path.join(HERE, f) for f in ensure_samples()]
    rows = []
    for p in files:
        r = analyse(p)
        if r:
            rows.append(r)
    print("\n=== Summary ===")
    print(f"{'file':20s} {'chars':>7} {'distinct':>8} {'avg len':>8} {'entropy':>8} {'ratio':>8} {'saving':>8}")
    for r in rows:
        print(f"{r['file']:20s} {r['chars']:>7} {r['distinct']:>8} {r['avg_code_length']:>8.3f} "
              f"{r['entropy']:>8.3f} {r['ratio_orig_over_comp']:>7.2f}: {r['saving_pct']:>7.1f}%")
    json.dump(rows, open("q2_results.json", "w"), indent=1)


if __name__ == "__main__":
    main()