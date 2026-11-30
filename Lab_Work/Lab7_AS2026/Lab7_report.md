# Lab 7: Greedy and Randomised Algorithms

'lab7_q1_greedy.py',  'lab7_q2_huffman.py', 'lab7_q3_graphs.py',  'lab7_q4_randomized.py'
(plots: 'q3_mst_timing.png ','q4_quickselect.png')

**All of the programs run from their separate folders. This means they can be run from any location. They will also generate the required input files (`activities.txt`, `sample_english.txt`, `sample_code.txt`, `sample_dna.txt`, `sample_skewed.txt`, `graph.txt`, `graph_negative.txt`) to use as samples. However for Q1, Q2 and Q3 the program can run using your own files, just pass them when running on the command line (see top of the programs for details).

**These programs were all run on Python 3.11. All were run using pure Python code. Only one program was run at a time. The actual running times will vary depending on the machine. We are interested in comparing the differences between the methods. All of the programs have assert statements to ensure the correct results (see below for details). All of the randomised experiments had a set seed.

---

## Q1: Activity Selection & Knapsack

### Part 1: Greedy Algorithm (Earliest Finish Time)

The activities are half-open intervals meaning that they can start at the same time another finishes. The algorithm sorts the list of activities by finish time. At any point we keep track of the latest finishing time. If an activity starts at or after this time, we take it. The algorithm runs in Θ(n log n) time as we must sort. The input is taken from a file with one line per activity (`activities.txt`) with activity start and finish time.

Selected Activities (4 out of 11 total activities):

```
[1, 4)
[5, 7)
[8, 11)
[12, 16)
```

**Why this is optimal (Exchange Argument). Take the first activity to finish (a1). Take any optimal schedule and replace the first activity with a1. As a1 finishes no later than the activity it is replacing it cannot overlap with anything later. The schedule has the same length. Therefore there must be some optimal schedule that includes a1. We are now left with the same problem but with the activities that start after a1 finishes. This was checked using 3,000 random examples of 1-10 activities. The earliest finish time algorithm always produced the optimal solution.

### Part 2: Other Greedy Algorithms & Random Testing

A generic greedy algorithm takes the activities in the order dictated by the algorithm. An activity is taken if it does not overlap any previously taken activity. For the sample file, we see the earliest finish time gives us 4 activities. The shortest duration gives 4 activities, but a different combination. The earliest start time gives us only 3 activities.

[(0, 6), (6, 10), (12, 16)]
To find examples where the algorithm is strictly worse, we randomly generated examples. We generated examples with between 3 and 8 activities. The start times were between 0-19 and the durations were between 1-12. We kept generating examples until we had an example where the algorithm gave us fewer activities. Once found we reduced the example by removing activities until the algorithm was still giving us fewer activities.
The earliest start time algorithm will give us fewer activities for:

[(0, 9), (2, 3), (5, 15)]
Earliest finish time – 2 activities [(2, 3), (5, 15)]
Earliest start time – 1 activity [(0, 9)]
As the first activity is very long it blocks both of the other activities.
The shortest duration algorithm will give us fewer activities for:
[(10, 18), (16, 20), (18, 22)]
Earliest finish time – 2 activities [(10, 18), (18, 22)]
Shortest duration – 1 activity [(16, 20)]
As the shortest activity is in between the other two activities it cannot be included.
How often the algorithm gives us fewer activities. Using 10,000 randomly generated examples with 8 activities. The percentages depend on the random generator.
Algorithm
Examples where the algorithm gives fewer activities.
Earliest finish time 0/10000 (Optimal)
Earliest start time 3346/10000 (33.5%)
Shortest duration 355/10000 (3.5%)
We never got the earliest start or shortest duration algorithms giving us more activities than the earliest finish time algorithm.

### Part 3: Fractional Knapsack
Sort the items by value/weight (largest first). Take as many as possible of the items. When we reach an item that can no longer be taken, take whatever portion of this item that can be taken. The portions are exact. Example. Items with values (60, 10), (100, 20), (120, 30). Knapsack capacity is 50. Ratios are 6, 5, 4. Take items 1 and 2 (total weight = 30). 2/3 of item 3 can be taken (weight = 20). Total value is 60+100+80 = 240.

This was tested by comparing our greedy solution with an alternative solution (take each item and cut it into unit weight pieces. Each piece will have value v/w. Solve resulting knapsack with dynamic programming). 300 randomly generated examples were tested. We also confirmed that the fractional solution was never smaller than the 0/1 solution. This works because if there is some weight of an item with a lower ratio in our knapsack, and there is unused capacity of an item with a higher ratio. By swapping we can increase our value. Therefore the optimal solution will have the items in order of ratio.

### Part 4: 0/1 Knapsack Solution with Same Rule & Dynamic Programming
The greedy solution will try to take items in order of ratio. But only take items that can fully fit. The DP solution uses the standard table with complexity Θ(nW).

Using the same example, we see the greedy solution will take items 1 and 2 (value = 160). Item 3 will not fully fit. Using dynamic programming we see that the optimal solution is 220 (items 2 and 3). Ratio = 0.727.
Random Testing (All examples are seeded). The DP was used as the reference for all examples.

Example
Number of Examples
Greedy not Optimal
Worst Ratio of Greedy/Optimal
Greedy/Optimal
Items
Worst Ratio of Best(greedy, single item).
Uniform Random (2-10 items)
50000
8814 (17.6%)
0.1111
3/27 (W=13)
[(3, 1), (43, 18), (27, 13)]
0.5682
Heavy Item Trap
50000
49999 (100.0%)
0.0194
2/103 (W=100)
[(2, 1), (103, 100)]
1.0000

The worst ratio for uniform random examples was 0.1111. The greedy solution takes 3 items, whereas the optimal solution takes 27 items (Capacity = 13). The light item with the best ratio is taken first. Neither of the heavy items will fit in this case (only 12 units of space left). 17.6% of examples were not optimal.

The worst ratio for heavy item trap examples was 0.0194. 2 items vs 103 items.
There is no lower limit to the ratio. If we have items with values (2, 1) and (W, W). Our knapsack can take W units. The greedy solution will take item 1, and item 2 won’t fit. Greedy solution = 2 items. Optimal solution = W items. Ratio = 2/W. For W = 10, 100, 1000 we get ratios of 0.2, 0.02, 0.002 (Printed by program). Therefore the best ratio depends on how much effort we put into finding it. There is no guarantee. However, by adding one line we can guarantee a solution. Take the best of (greedy solution, most valuable single item). This always gave us a solution of at least half of the optimal. This was asserted in all 100,000 examples. The lowest ratio was 0.5682 for uniform random examples. This is because the greedy solution will always take at least the items before the first item that does not fit and this item. This will give us a value of at least the fractional optimal solution. Which gives us at least the 0/1 optimal solution. Therefore one of the two parts must be at least half.
Why the fractional solution can be solved exactly but the 0/1 solution cannot. As we can always fill the remaining space with part of the next best item, there is no wastage. Whereas with the 0/1 solution we may have a high ratio item that doesn’t fit. This causes the exchange argument to fail (no parts can be swapped). We require a dynamic programming solution or approximation for large examples.

## Q2: Huffman Coding
### Part 1: Building the Tree
Count the frequency of each character in the file using `collections.Counter`.
Add a leaf node for each character to a priority queue (`heapq`). Each entry has the format (frequency, counter, node). The counter ensures that nodes will never be compared directly.
Repeat until only one node remains. Pop the two nodes with the lowest frequency. Create a new internal node with a frequency equal to the sum of the two nodes’ frequencies. The two nodes become the children of the new node.
Read the codes from the tree. Left branches = 0. Right branches = 1. If there is only one unique character in the file, the code will be 0.
This runs (unique symbols - 1) times. We perform Θ(log n) operations on the heap. The tree can be built in Θ(n log n) time (n = unique symbols). Rare characters will be merged first. This means they will be at the deepest level and have the longest codes. The program will also assert that no code is a prefix of any other. This is what allows us to decode without any separators.

### Part 2: Code Table (sample_english.txt – 1643 characters)
| Symbol | Frequency | Code | Length |
|---|---|---|---|
| `' '` | 269 | `110` | 3 |
| `'e'` | 164 | `001` | 3 |
| `'t'` | 139 | `1110` | 4 |
| `'a'` | 115 | `1011` | 4 |
| `'s'` | 101 | `1001` | 4 |
| `'o'` | 100 | `1000` | 4 |
| `'i'` | 86 | `0101` | 4 |
| `'r'` | 84 | `0100` | 4 |
| `'n'` | 78 | `0000` | 4 |
| `'h'` | 76 | `11111` | 5 |
| `'l'` | 46 | `01110` | 5 |
| `'d'` | 43 | `01100` | 5 |
| `'c'` | 42 | `00011` | 5 |
| `'m'` | 36 | `111101` | 6 |
| `'g'` | 29 | `101011` | 6 |
| `'p'` | 27 | `101010` | 6 |
| `'f'` | 25 | `101000` | 6 |
| `'u'` | 23 | `011110` | 6 |
| `'y'` | 22 | `011011` | 6 |
| `'\n'` | 21 | `000101` | 6 |
| `'w'` | 21 | `011010` | 6 |
| `'b'` | 18 | `000100` | 6 |
| `'.'` | 14 | `1111000` | 7 |
| `'v'` | 13 | `1010011` | 7 |
| `','` | 12 | `0111111` | 7 |
| `'k'` | 11 | `0111110` | 7 |
| `'T'` | 4 | `101001011` | 9 |
| `'x'` | 4 | `111100100` | 9 |
| `'j'` | 3 | `101001001` | 9 |
| `"'"` | 2 | `1010010101` | 10 |
| `'C'` | 2 | `1111001010` | 10 |
| `'D'` | 2 | `1111001011` | 10 |
| `'G'` | 2 | `1111001100` | 10 |
| `'P'` | 1 | `1010010000` | 10 |
| `'W'` | 1 | `1010010001` | 10 |
| `'q'` | 1 | `1010010100` | 10 |
| `':'` | 1 | `11110011010` | 11 |
| `'A'` | 1 | `11110011011` | 11 |
| `'E'` | 1 | `11110011100` | 11 |
| `'H'` | 1 | `11110011101` | 11 |
| `'I'` | 1 | `11110011110` | 11 |
| `'K'` | 1 | `11110011111` | 11 |
 
This table was printed for all files. Common characters have short codes. ' ' = 3 bits. 'e' = 3 bits. 't' = 4 bits. Unique characters have longer codes (10-11 bits). For the sample_dna.txt file, there are only 4 letters and they are almost equally likely. This means the code length is always 2.

| Symbol | Frequency | Code | Length |
|---|---|---|---|
| `'A'` | 1030 | `11` | 2 |
| `'C'` | 1013 | `10` | 2 |
| `'G'` | 994 | `01` | 2 |
| `'T'` | 963 | `00` | 2 |

For the sample_skewed.txt file, the letters are used with a probability of around 70%, 15%, 10%, 5%. This means the common letter has a code length of 1:

| Symbol | Frequency | Code | Length |
|---|---|---|---|
| `'a'` | 2805 | `1` | 1 |
| `'b'` | 596 | `00` | 2 |
| `'c'` | 392 | `011` | 3 |
| `'d'` | 207 | `010` | 3 |
 
The first few rows for the sample_code.txt file (Copy of Huffman program). 80 unique symbols.
| Symbol | Frequency | Code | Length |
|---|---|---|---|
| `' '` | 1661 | `01` | 2 |
| `'e'` | 597 | `1011` | 4 |
| `'t'` | 437 | `1000` | 4 |
| `'o'` | 381 | `0000` | 4 |
| `'r'` | 368 | `11110` | 5 |
| `'a'` | 334 | `11101` | 5 |
| `'s'` | 324 | `11011` | 5 |
| `'i'` | 319 | `11010` | 5 |
| `'n'` | 302 | `11000` | 5 |
| `'c'` | 211 | `00110` | 5 |

### Part 3: Encoding & Decoding
Encoding takes each character and replaces it with the code. Decoding uses the tree to traverse from the root. If we have a 0 we move left. If we have a 1 we move right. When we reach a leaf node we print out the character and return to the root. We assert that the decoded text matches the original for all files. We also assert that the length of the bit string is Σ frequency code length. We assert that no code is a prefix. All 4 files passed.

### Part 4: Compression Ratio (Compared to Fixed 8bits)

As a baseline we assume 8bits per character (All 4 files are plain ASCII). The compression ratio is calculated by dividing the number of bits by the number of bits in the Huffman solution. The final column shows a rough estimate of the extra bits per unique character needed to store the code table (8bits for the character and 8bits for the code length).
| File | Characters | Distinct symbols | Original (bits) | Huffman (bits) | Size vs 8-bit | **Ratio (original : Huffman)** | Saving | Avg code length | Entropy | Ratio incl. estimated header |
|---|---|---|---|---|---|---|---|---|---|---|
| sample_english.txt | 1,643 | 42 | 13,144 | 7,103 | 54.0% | **1.85 : 1** | 46.0% | 4.323 | 4.289 | 1.69 : 1 |
| sample_code.txt | 8,010 | 80 | 64,080 | 38,331 | 59.8% | **1.67 : 1** | 40.2% | 4.785 | 4.749 | 1.62 : 1 |
| sample_dna.txt | 4,000 | 4 | 32,000 | 8,000 | 25.0% | **4.00 : 1** | 75.0% | 2.000 | 2.000 | 3.97 : 1 |
| sample_skewed.txt | 4,000 | 4 | 32,000 | 5,794 | 18.1% | **5.52 : 1** | 81.9% | 1.448 | 1.318 | 5.46 : 1 |
 
We can see that the gains depend on how varied the frequencies are. The most compressed file was sample_skewed.txt (5.52:1) due to one letter making up 70% of the text. The regular English and source code files were compressed to around 54% of the original (due to having a few dozen unique characters with very varied frequencies). The DNA-like file had 4 equally likely letters. This means the best compression we can achieve is 2 bits per letter giving us exactly 4.00:1. Compared to 8bits this seems like a good compression ratio. However we’re simply removing the waste caused by using 8bits.

- **Huffman gives us a good compression ratio as it is close to the entropy. The average code length (L) will always be between H and H+1. Where H is the entropy of the character distribution. (Asserted). For the English file we had a code length of 4.323 compared to an entropy of 4.289. For the skewed file we had a bigger difference between the two (1.448 vs 1.318). This is because we can never have a code length shorter than 1. This has a greater impact when there is a high probability of one symbol.

- **The code table adds overhead. By including an estimate for the header the compression ratio for the English file dropped to 1.69. For small files this can have a big impact. For large files it becomes negligible.
- Huffman is optimal for individual bit codes. Grouping characters or using arithmetic coding can give us a better compression ratio.

---

## Q3: Shortest Path & Minimum Spanning Tree

### Part 1: Dijkstra’s Algorithm with Binary Heap

The graph is read from a file. The first line is V E. After that there is one line per directed edge (u v w). Vertices are labelled 0...V-1. For example, (graph.txt - Sample from textbook). s = 0, t = 1, y = 2, x = 3, z = 4.
```
5 10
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
```
At any point we have a tentative distance to all of the vertices. We also have a heap (heapq) of (distance, vertex). We repeatedly pop the closest vertex. The first time we pop a vertex it will have its final distance. For each outgoing edge to vertices not yet final, we relax the edge and add the new distance to the heap. We ignore the old entries in the heap. We have a parent array to record the paths. The algorithm runs in O((V+E) log V) time. The output for source 0:

| Vertex | Distance from 0 | Path |
|---|---|---|
| 0 | 0 | 0 |
| 1 | 8 | 0 → 2 → 1 |
| 2 | 5 | 0 → 2 |
| 3 | 9 | 0 → 2 → 1 → 3 |
| 4 | 7 | 0 → 2 → 4 |

We can see that the distances are correct. The shortest path from 0->2 is 5. 2->1 is 3 (Total = 8). 1->3 is 1 (Total = 9). 2->4 is 2 (Total =7). Any unreachable vertices will print as unreachable. We assert that Dijkstra’s algorithm gives the same result as Bellman-Ford for 500 randomly generated directed graphs with non-negative weights (Includes unreachable vertices).

### Step 2: Kruskal and Prim

- **Kruskal:**

Sort the edges. Go through them and only take the edge if the two nodes are in different components (union find structure using path halving and union by rank). Stop when you have V-1 edges. Time complexity is O(ElogE) = O(ElogV).

- **Prim:**
Grow the tree from node 0. Binary heap is used to hold edges that could be added to the tree. Pull the smallest edge from the heap. If the furthest node is already in the tree then skip, otherwise add the edge to the tree and push the new nodes edges. Time complexity O(ElogV) using a binary heap.
The sample graph gives a total weight of 10. Kruskal adds edges with weights (1,3,1), (1,2,2), (2,4,2), (0,2,5). Prim adds edges with weights (0,2,5), (2,1,2), (1,3,1), (2,4,2).

### Step 3: Verify algorithm on random graphs.
For 500 random connected graphs, with between 2 and 40 nodes and up to 4V edges (with weights between 1 and 20 so there are many edges with the same weight). Kruskal and Prim always gave the same total weight. We checked that the result was indeed a spanning tree (V-1 edges, acyclic). For 200 more small graphs (between 2 and 6 nodes), both algorithms gave the same result, which also matched the minimum found by checking all possible spanning trees. Since there are many edges with the same weight, the spanning trees can be different.

### Step 4: Timing (V = 1,000)
Random connected graphs. Weights were randomly assigned to between 1 and 1,000,000. Two graphs were used each time. The median of 5 timing measurements is given for each run of the program. For Prim, the median is presented with and without the time to create the adjacency lists. This was done 6 times on the same machine as there was quite a bit of variance in each individual run. The heap-based version of Prim for the dense graph varied from 142ms to 282ms. The table shows the median values (with min-max in brackets). The 6 runs are detailed below. An O(V²) array-based version of Prim is included as it is not required for the lab but was included since it is the textbook solution for dense graphs. All versions calculated the same total weight for the MST.

| Graph | V | E | Kruskal | Prim (binary heap, incl. building adjacency lists) | Prim (binary heap only) | *Extra:* Prim O(V²) array | Edges Kruskal examined |
|---|---|---|---|---|---|---|---|
| sparse (E = 3V) | 1,000 | 3,000 | **1.5 ms** (1.1–1.9) | 3.5 ms (2.2–3.8) | 2.8 ms (1.6–3.0) | 18.5 ms (13.0–22.7) | 2,599 of 3,000 |
| dense (E = V²/4) | 1,000 | 250,000 | **91.0 ms** (72.1–106.3) | 275.6 ms (264.5–419.1) | 160.4 ms (142.1–282.0) | 80.9 ms (74.1–103.1) | 4,256 of 250,000 |

Timing results for 6 runs (ms):

| Run | sparse: Kruskal | sparse: Prim (heap only) | sparse: Prim (incl. adjacency) | sparse: Prim (array) | dense: Kruskal | dense: Prim (heap only) | dense: Prim (incl. adjacency) | dense: Prim (array) |
|---|---|---|---|---|---|---|---|---|
| 1 | 1.22 | 2.86 | 3.84 | 20.88 | 106.29 | 282.04 | 419.14 | 103.06 |
| 2 | 1.66 | 2.82 | 3.49 | 22.66 | 94.78 | 151.3 | 266.39 | 82.94 |
| 3 | 1.9 | 3 | 3.7 | 16.2 | 87.3 | 142.1 | 264.5 | 78.8 |
| 4 | 1.3 | 1.7 | 2.3 | 13.7 | 72.1 | 163.3 | 297.1 | 74.1 |
| 5 | 1.8 | 2.9 | 3.6 | 22.7 | 83.3 | 157.5 | 275.3 | 78.9 |
| 6 | 1.1 | 1.6 | 2.2 | 13 | 98.2 | 227.2 | 275.9 | 93.7 |

![MST timing](q3_mst_timing.png)

### Who won?

Kruskal performed better than Prim in all runs. In the sparse graph the speed improvement was between 1.3 and 2.3 times faster. In the dense graph the improvement was between 1.6x and 2.7x faster (or 1.8x to 3.1x and 2.8x to 4.1x respectively if considering the Prim that included the time to create the adjacency lists). There was variation in how much of an improvement Kruskal had over Prim depending on the run.
Why?

Overall they are tied with both being O(E log V). In the dense graph the log factor becomes very similar, as log E ~ 2 log V. So the difference was due to the constants involved.
Kruskal has a main sort operation. This was faster as it was done in C (Python). Whilst Prim had a lot of operations done in interpreted Python with the push and pops from the heap.
Kruskal can terminate early. It only considered 4256 edges out of 250,000 dense edges (2599 out of 3000 for the sparse graph), as the lightest few thousand edges would have connected the graph with random weights. However, all the edges were still sorted (hence the reason why the dense graph is still relatively quick at around 70-110ms).
Prim had to create adjacency lists for both directions of edges. This was very slow taking around 90-120ms for the dense graph (varied per run). This is a large part of the total time taken.
The additional array-based Prim shows the other side of the textbook rule. It has a high time complexity of O(V² ), however this isn’t dependent on the number of edges. Therefore it performed very badly on the sparse graph being between 9-17x slower than Kruskal. On the dense graph it was between 1.8x and 2.7x faster than the heap-based Prim. It was also pretty close to Kruskal (between 0.88x and 1.03x than Kruskal across the 6 runs). The general rule is that heap-based Prim/Kruskal are best for sparse graphs and array-based Prim for dense graphs. However it is worth noting that in this example the array-based Prim didn’t perform any better than Kruskal on the dense graph due to the sorting being done in C in Kruskal. Also these are just single machine runs using pure Python with random weights. The variance shows that we shouldn’t trust the exact ratios but just the order. If we were to use a compiled language, then we could get different results based on adversarial weight ordering (Kruskal would have to consider a lot more edges) or other data.

### Step 5: Dijkstra with negative edge.
The graph_negative.txt file contains 3 nodes. The edges are 0 -> 1 (4), 0 -> 2 (5), 2 -> 1 (-3). Source is 0.
| | dist(1) | dist(2) | path to vertex 1 |
|---|---|---|---|
| Dijkstra | **4** | 5 | 0 → 1 |
| Bellman–Ford (correct) | **2** | 5 | 0 → 2 → 1 (5 + (−3) = 2) |

Dijkstra pulls node 1 from the priority queue first (smallest tentative distance). This means that it will declare it to be final. This is only safe if all other paths to node 1 are >= the shortest tentative distance. This is the case if there are no negative edges. In this graph, the path to node 1 via node 2 is longer to start with (5). However, a negative edge means that the distance becomes less than 4. As node 1 was declared to be final, the answer will not be updated. We randomly generated 10,000 small random digraphs with exactly 1 negative edge (no negative cycles so shortest paths exist). Dijkstra gave incorrect distances for at least one node 169 times (1.7%). Whilst this is not common for random graphs, nothing guarantees that the result will be correct. For graphs with negative edges (but no negative cycles), Bellman-Ford (O(VE)) should be used.
---
## Q4: Randomised Algorithms
### Step 1: Quickselect with randomisation.
Quickselect is used to find the k-th smallest element (k = n/2, hardest case). A random pivot is selected. The elements are partitioned into less than, equal to and greater than the pivot (3-way partitioning to handle duplicates). We then recurse on the partition containing the k-th element. We wrote two versions of this. The first used list comprehension. This meant that the partition was done in the interpreter’s fast loops. Extra memory was used (O(n)). The second version was an in-place version using Dutch National Flag partitioning. Both versions gave the same result as sorted(a)[k] on 3200 random arrays.

As the pivot is random, the runtime doesn’t depend on the order of the input. The average case is Θ(n). The worst case is Θ(n²) but the probability of this happening is vanishingly small. For the median, the average number of elements looked at is known to be 2 + 2ln2 ≈ 3.39n. Our in-place version looked at 3.21n elements (Mean of 40 runs with n=100,000).

Timing (Best of between 3-5 runs on the same random integer array. k=n/2).
| n | Quickselect (list comprehensions) | Quickselect (in place) | `sorted(a)[k]` (built-in, C) | Merge sort in Python, then index | `sorted()` time / quickselect (lists) | merge sort time / quickselect (in place) |
|---|---|---|---|---|---|---|
| 10,000 | **1.3 ms** | 2.3 ms | 1.8 ms | 18.9 ms | 1.3× | 8.1× |
| 30,000 | **5.3 ms** | 12.3 ms | 6.0 ms | 63.0 ms | 1.1× | 5.1× |
| 100,000 | **12.0 ms** | 37.4 ms | 23.2 ms | 174.5 ms | 1.9× | 4.7× |
| 300,000 | **47.0 ms** | 83.3 ms | 80.5 ms | 758.8 ms | 1.7× | 9.1× |
| 1,000,000 | **148.4 ms** | 439.6 ms | 264.5 ms | 2.68 s | 1.8× | 6.1× |

![Quickselect Timing](q4_quickselect.png)

- **Fair comparison:** Using merge sort (Python) and then indexing into the array, quickselect performed much better. The in-place version was 6.1x faster and the list version was 18x faster (for n=1,000,000). This is because it doesn’t ever sort the entire array.

- **Using the built-in sorted() function:** The list version was roughly 1.8x faster for n=10⁶. However, the in-place version is slower than sorted() (440ms vs 265ms). This is because sorted() is compile C code. The in-place version is in the interpreter. This is more of a problem with Python than the algorithm itself. If using a compiled language, quickselect will be much faster (Θ(n)) than sorted() (Θ(n logn)).

- **Growth:** The list version increased by 12.3x between n=10⁵ and n=10⁶. The sorted() function increased by 11.4x and merge sort increased by 15.4x. The first two are too close to tell if they are linear or n logn. The constants are clear.

### Step 2: Miller-Rabin vs Trial Division.
**Miller-Rabin:**
We write n-1 = 2 sd. We pick a random base a in [2,n-2]. Calculate x = a d mod n. If x = 1, x = n-1 or x becomes n-1 after repeated squaring (up to s-1 times), then n passes the round. Otherwise a is a witness and n is definitely composite. If n is prime, it will always pass. If n is composite, then at most 1/4 of the bases will pass. After k independent rounds the probability of incorrectly saying a composite is prime is at most 4 -k. For k=20 this is <10⁻¹². The cost is k modular exponentiations. Polynomial in number of digits. Trial division checks odd divisors up to sqrt(n). For a 12 digit number this is up to ~500,000 divisions. Exponential in number of digits. The program also uses the shortcut of rejecting multiples of primes up to 37. This can be turned off (required for part 3).

**They agree:**
Both methods gave the same result for all n between 0 and 20000 (with and without shortcut). All numbers gave the same result.

**20 random 12 digit numbers** (Random seed used). Miller-Rabin was run for 20 rounds. Trial division was only run once and Miller-Rabin was run for the mean of 200 runs.
| Number | Trial division | Miller–Rabin (20 rounds) | Trial division time | Miller–Rabin time |
|---|---|---|---|---|
| 394096041694 | composite | composite | 1.3 µs | 0.2 µs |
| 682644407852 | composite | composite | 0.6 µs | 0.1 µs |
| 485114300537 | composite | composite | 7.7 µs | 7.4 µs |
| 517224291557 | composite | composite | 9.0 µs | 7.1 µs |
| 629890535697 | composite | composite | 0.8 µs | 0.1 µs |
| 805551664347 | composite | composite | 0.3 µs | 0.1 µs |
| 605991592024 | composite | composite | 0.3 µs | 0.1 µs |
| 351691341489 | composite | composite | 0.3 µs | 0.1 µs |
| 102397408006 | composite | composite | 0.2 µs | 0.1 µs |
| 785740152505 | composite | composite | 0.5 µs | 0.2 µs |
| 505616946761 | composite | composite | 10.5 µs | 7.3 µs |
| 470064120312 | composite | composite | 0.4 µs | 0.1 µs |
| 331524391015 | composite | composite | 0.7 µs | 0.2 µs |
| 731612841065 | composite | composite | 0.3 µs | 0.2 µs |
| 322560137764 | composite | composite | 0.2 µs | 0.1 µs |
| 662961161696 | composite | composite | 0.2 µs | 0.1 µs |
| 848771711742 | composite | composite | 0.2 µs | 0.1 µs |
| 977911133486 | composite | composite | 0.2 µs | 0.1 µs |
| 198107375454 | composite | composite | 0.2 µs | 0.1 µs |
| 997909233135 | composite | composite | 0.3 µs | 0.1 µs |

For a prime, the loop will run until sqrt(n). This meant trial division took between 20.6ms and 57.3ms (total of 785ms). However, Miller-Rabin only took between 131.8μs and 217.0μs (total of 3.5ms). This made it around 223x faster. The bigger the number, the bigger the difference. Every 2 extra digits makes trial division roughly 10x slower. Whereas Miller-Rabin only increases polynomially.
### Step 3: One round of Miller-Rabin for the Carmichael number 561.
561 = 3 11 17 is a Carmichael number. This means that a n-1 ≡ 1 mod 561 for all bases a coprime to 561. This tricks the basic Fermat test. For this number n-1 = 560 = 2⁴ 35. We will run Miller-Rabin without the shortcut for small primes. With the shortcut, 561 will be rejected immediately (3 divides it). Giving 0 prime answers in 1000 runs.

Exact values for all bases a = 2 ... 559 (558 bases in total).
Only 8 bases pass the strong test (a = 50, 101, 103, 256, 305, 458, 460, 511). This means that with one round of testing, there is only an 8/558 = 1.43% chance of returning prime. This is much lower than the general bound of 25%. 318 bases pass The Fermat test (57.0%). This is why Carmichael numbers are an issue.

We ran Miller-Rabin for 1 round on 561 1000 times (fixed seed). This gave us 17 prime answers (1.7%). This should give us around 14.3 answers. The standard deviation is around 3.8 so this is within 1 standard deviation. More rounds will reduce the error geometrically.

| Rounds | 'Prime' answers out of 100,000 | Observed | Exact p^k |
|---|---|---|---|
| 1 | 1,377 | 1.377% | 1.434% |
| 2 | 14 | 0.014% | 0.021% |
| 3 | 0 | 0.000% | 0.000% |
| 4 | 0 | 0.000% | 0.000% |
| 5 | 0 | 0.000% | 0.000% |

Why does the strong test catch 561 more often? There are other square roots of 1 besides +/-1. There are 8 square roots of 1 mod 561 (as there are 3 distinct prime factors). As 561 is a Carmichael number, a base coprime to it will always satisfy a^560 ≡ 1. Therefore the witness must be found in the squaring sequence. When it reaches 1 it won’t have gone through -1. The element before the 1 will be a square root of 1 that isn’t +/-1, which can’t happen with a prime. This means 561 must be composite. There are only 8 bases out of 558 that will not expose this.
---
## Notes & Limitations
The timings are taken from one machine and are pure Python. The timings will vary by a few percent across multiple runs. The MST timings were taken once (median of 5 runs) on one random graph for each density.
The percentages for Q1 (33.5%, 3.5%) and worst ratios depend on the random generators described above. However, the counter examples are valid for any input.
The estimated header for Q2 assumes 16 bits per unique symbol.
To replicate, run: python lab7_q1_greedy.py, python lab7_q2_huffman.py, python lab7_q3_graphs.py, python lab7_q4_randomized.py. Q1 and Q2 will take seconds to run. Q3 will take less than half a minute. Q4 will take about a minute. For example: python lab7_q2_huffman.py myfile.txt, python lab7_q3_graphs.py mygraph.txt 0, python lab7_q1_greedy.py my_activities.txt.

Both algorithms return a total weight of 10. The edges chosen are (1,3,1), (1,2,2), (2,4,2) and (0,2,5) by Kruskal and (0,2,5), (2,1,2), (1,3,1), (2,4,2) by Prim. These form the same spanning tree.

### 3. Verifying with random connected graphs.

After testing with 500 random connected graphs (between 2 and 40 vertices, up to 4V edges. Weights between 1 and 20 so many are the same). Kruskal and Prim always returned the same total weight. The results were verified to be spanning trees (contain V-1 edges, no cycles and connected). With 200 further small graphs (2-6 vertices) Kruskal and Prim both returned the same minimum as found by checking all possible spanning trees. (As there are many weights with the same value, there can be multiple spanning trees.)

### 4. Timing (V=1,000)

A random connected graph (random spanning tree with random additional edges). Weights between 1 and 1,000,000. Time taken is the median of 5 attempts using the same edge list. Prim needs adjacency lists to be constructed so timings are given with and without this. An extra O(V²) version of Prim is included as it wasn't required by the lab, but is the textbook choice for dense graphs. All three methods returned the same MST weight.

Graph V E Kruskal Prim (Binary Heap, including adjacency list construction) Prim (Binary Heap) Extra: Prim (O(V²) array) Edges Checked by Kruskal
sparse (E = 3V) 1000 3000 1.22ms 3.84ms 2.86ms 20.88ms 2599/3000
dense (E = V²/4) 1000 250000 106.29ms 419.14ms 282.04ms 103.06ms 4256/250000
[PICTURE: MST timings]
Who Wins?

Kruskal was faster than Prim for both graphs. Around 2.3x faster than the heap version for the sparse graph and 2.7x faster for the dense graph. If Prim has to construct its adjacency lists then it is 3.1x and 3.9x slower.

Reasons:
They are tied asymptotically. They are both O(E log V) with a binary heap. For dense graphs log E ≈ 2 log V so the difference is only in the constants. Kruskal performs one sort (done quickly in C) whereas Prim performs multiple pushes and pops which are all interpreted. Kruskal terminates early. In the dense graph only 4256 edges were checked (compared to 250,000). This is because random weights mean the lightest thousand or so edges connect the graph. However, the sort is still performed on all edges which is why the dense graph is still around 100ms. Prim requires adjacency lists to be created for both directions of every edge. This takes 107.31ms for the dense graph.
The additional array version of Prim shows that the textbook rule is reversed. It doesn't have a dependency on E, so performs badly on sparse graphs (around 17x slower than Kruskal). But on dense graphs it is around 2.7x faster than the heap version and similar to Kruskal. This is consistent with the usual rule. However, on dense graphs the array version only ties with Kruskal. This is because the sort is done in C and terminates early. These are timings on a single machine for pure Python code. Using a compiled language, adversarial weighting of edges (making Kruskal check lots more edges) or other data will change the results.

### 5. Dijkstra with negative edge.

There are 3 vertices in graph_negative.txt. The edges are 0 -> 1 (weight 4), 0 -> 2 (weight 5) and 2->1 (weight -3). Source is 0.

dist(1) dist(2) Path
Dijkstra 4 5 0->1
Bellman-Ford (Correct) 2 5 0->2->1 (5 + (-3) = 2)

Dijkstra will pop vertex 1, since it has the smallest tentative distance (4). This is only safe if all other paths to 1 are at least as long as the shortest tentative distance. This is true when no edges have negative weights. However, in this case the path using vertex 2 is longer initially (5) but eventually gets shorter due to the negative edge. This means the answer of 4 is not updated. Testing randomly with 10,000 small random digraphs with exactly 1 negative edge (no negative cycles so shortest paths exist). Dijkstra returned incorrect distances for at least 1 vertex 169 (1.7%) of the time. This is rare for random graphs but cannot be guaranteed. For graphs with negative edges (but no negative cycles), Bellman-Ford (O(VE)) is the safe option.
---

## Q4: Randomised Algorithms

### 1. Randomised quickselect vs sort.

Quickselect finds the k th smallest element (k = n/2, the median - hardest case). A random pivot is selected and the array is divided into 3 parts: less than, equal to and greater than the pivot. This is then repeated with the section containing the kth position. The other sections are discarded. There are two versions of this algorithm. The list comprehensions version (with a fast partition in the interpreter, extra O(n) memory) and an in-place version with Dutch National Flag partition. Both give the same result as sorted(a)[k] for 3200 random arrays (with and without many duplicates).

Since the pivot is random the time isn't affected by the order of the array. The average case time is Θ(n) and the worst case is Θ(n²) but this has diminishing probability. The average number of elements scanned for finding the median is known to be 2 + 2 ln 2 ≈ 3.39n. For the in-place version 3.21n elements were scanned (mean over 40 runs with n = 100000).

Timing (fastest of 3-5 runs using the same random integer array for all methods. k = n/2):

n Quickselect (List Comprehensions) Quickselect (In Place) sorted(a)[k] (Built in, C) Merge Sort (Python) sorted() / quickselect (lists) merge sort / quickselect (in place)
10000 1.3ms 2.3ms 1.8ms 18.9ms 1.3 8.1
30000 5.3ms 12.3ms 6.0ms 63.0ms 1.1 5.1
100000 12.0ms 37.4ms 23.2ms 174.5ms 1.9 4.7
300000 47.0ms 83.3ms 80.5ms 758.8ms 1.7 9.1
1000000 148.4ms 439.6ms 264.5ms 2680ms 1.8 6.1
[PICTURE: quickselect timings]

Fair comparison (same language). Quickselect wins clearly compared with a sort written in Python (merge sort then index). The in-place version is 6.1x faster and the list version is 18x faster for n = 1,000,000. This is because it never sorts the array. Compared with the built in sorted() function. The list version is around 1.8x faster for n = 10⁶. However, the in-place version is slower than the built in function (around 440ms vs 265ms). This is because the built in function is compiled C code, whereas the in-place version is in a loop in the interpreter. This is more to do with Python than the algorithm itself. In a compiled language quickselect would win due to being Θ(n) vs sorting being Θ(n log n). Between n = 10⁵ and 10⁶ the list version of quickselect increases by 12.3x, sorted() increases by 11.4x and merge sort increases by 15.4x. This means the first two are too close to tell if they are linear or n log n. The clear results are the constants.
### 2. Miller-Rabin vs Trial Division.

Write n-1 in the form 2 s.d where d is odd. Choose a random base a between [2, n-2]. Calculate x = a d mod n. If x = 1, x = n-1 or x becomes n-1 after repeated squaring (up to s-1 times) then n passes this round. Otherwise a is a witness and n is definitely composite. If n is prime it will always pass. If n is composite then at most 1/4 of bases will pass. After k independent rounds there is a maximum of 4 -k chance of a composite being returned as prime (k = 20 so <10⁻¹²). The cost is k modular exponentations which is polynomial in the number of digits. Trial division checks all odd divisors up to sqrt(n). For a 12 digit number this could be up to 500,000 divisions. It is exponential in the number of digits. The program also includes the common optimisation of excluding multiples of primes up to 37. This can be turned off (needed for part 3).

Consistent results. For all n between 0 and 20,000 (with and without optimisation) both methods gave the same results.

20 random 12 digit numbers (seeded). Miller-Rabin used 20 rounds. Trial division time is for 1 run and Miller-Rabin time is the average of 200 runs.

Number Trial Division Miller-Rabin (20 rounds) Trial Division Time Miller-Rabin Time
394096041694 Composite Composite 1.3μs 0.2μs
682644407852 Composite Composite 0.6μs 0.1μs
485114300537 Composite Composite 7.7μs 7.4μs
517224291557 Composite Composite 9.0μs 7.1μs
629890535697 Composite Composite 0.8μs 0.1μs
805551664347 Composite Composite 0.3μs 0.1μs
605991592024 Composite Composite 0.3μs 0.1μs
351691341489 Composite Composite 0.3μs 0.1μs
102397408006 Composite Composite 0.2μs 0.1μs
785740152505 Composite Composite 0.5μs 0.2μs
505616946761 Composite Composite 10.5μs 7.3μs
470064120312 Composite Composite 0.4μs 0.1μs
331524391015 Composite Composite 0.7μs 0.2μs
731612841065 Composite Composite 0.3μs 0.2μs
322560137764 Composite Composite 0.2μs 0.1μs
662961161696 Composite Composite 0.2μs 0.1μs
848771711742 Composite Composite 0.2μs 0.1μs
977911133486 Composite Composite 0.2μs 0.1μs
198107375454 Composite Composite 0.2μs 0.1μs
997909233135 Composite Composite 0.3μs 0.1μs

All 20 numbers were composite. This isn't surprising as around 1 in 27 numbers this large are primes. Both methods gave the same results. Neither method is slow. A random number will nearly always have a small factor so trial division will nearly always terminate quickly. This makes it faster or as fast as Miller-Rabin. The 3 numbers with a few μs have their smallest factor larger than 37 so Miller-Rabin has to perform a round.

Worse case for trial division.

20 random 12 digit primes (found using Miller-Rabin then confirmed using trial division).
Number Trial Division Miller-Rabin (20 rounds) Trial Division Time Miller-Rabin Time
839688578999 Prime Prime 33.0ms 141.5μs
342880277617 Prime Prime 28.7ms 154.8μs
505699441249 Prime Prime 34.3ms 178.2μs
269666667863 Prime Prime 31.3ms 184.0μs
652020279893 Prime Prime 47.0ms 217.0μs
970610039137 Prime Prime 57.3ms 153.7μs
131159736913 Prime Prime 20.6ms 174.8μs
387599547233 Prime Prime 38.9ms 197.3μs
524067183641 Prime Prime 41.9ms 179.2μs
348866709467 Prime Prime 34.2ms 196.2μs
876714243817 Prime Prime 53.4ms 182.9μs
791215432393 Prime Prime 53.6ms 157.1μs
769573471987 Prime Prime 29.4ms 175.3μs
144274301807 Prime Prime 21.7ms 185.7μs
503106340339 Prime Prime 42.6ms 196.6μs
852105355951 Prime Prime 54.7ms 208.4μs
854905902523 Prime Prime 55.0ms 180.2μs
754294009577 Prime Prime 28.9ms 131.8μs
408142183711 Prime Prime 34.5ms 196.3μs
495879261523 Prime Prime 44.2ms 134.5μs

For primes the loop will run until sqrt(n). This makes trial division take between 20.6ms and 57.3ms (785ms total). Whereas Miller-Rabin takes between 131.8μs and 217.0μs (3.5ms total). This makes it around 223x faster. The larger the number the bigger the difference. Every 2 extra digits increases the amount of work trial division has to do by a factor of around 10. Whereas Miller-Rabin only increases polynomially.

### 3. One round of Miller-Rabin for Carmichael number 561.

561 = 3 11 17 is a Carmichael number. This means that a n-1 ≡ 1 mod 561 for all bases a coprime to 561. This tricks the basic Fermat test. n-1 = 560 = 2⁴ 35. We are going to run Miller-Rabin without the optimisation (otherwise 561 gets rejected immediately as it is divisible by 3, resulting in 0 primes over 1000 runs).
Exactly how many bases a pass.

There are 558 bases (a = 2 ... 559). Only 8 of these pass the strong test (a = 50, 101, 103, 256, 305, 458, 460, 511). This means there is only an 8/558 = 1.43% chance of returning prime after 1 round. This is much lower than the general upper bound of 25%. 318 bases pass The Fermat test (57.0%). This is why Carmichael numbers are problematic.
Running 1000 rounds of Miller-Rabin with 1 round on 561 (fixed seed). This returns 17 primes (1.7%) and 983 composites. We know there should be around 14.3 primes. The standard deviation is around 3.8 so 17 is within 1 standard deviation and is consistent with the theory. Increasing the number of rounds reduces error geometrically.

Rounds Prime Answers (Out of 100,000) Observed Exact p^k
1 1377 1.377% 1.434%
2 14 0.014% 0.021%
3 0 0.000% 0.000%
4 0 0.000% 0.000%
5 0 0.000% 0.000%

Why 561 is caught more often by the strong test. Other than 1 and -1 there are other square roots of 1. There are 8 square roots mod 561 as there are 3 distinct primes. As it is a Carmichael number a^560 ≡ 1 for any a coprime to it. This means any witnesses must come from the squaring chain. This means it will reach 1 without reaching -1. The element before 1 will then be a square root other than 1/-1 which can't exist mod a prime. So 561 must be composite. Only 8 of the 558 bases avoid revealing this.
---

## Notes & Limitations

Times are taken from one machine. Pure Python code. Times may vary by a few percent between runs. MST times are single runs. They are the median of 5 attempts for one graph per density.
Failure rates in Q1 (33.5% and 3.5%) and worst ratios depend on the random generators described above. The counter examples are valid for any input.
The estimated header in Q2 is an assumption (16 bits per unique symbol).
To run the code: python lab7_q1_greedy.py, python lab7_q2_huffman.py, python lab7_q3_graphs.py, python lab7_q4_randomized.py. Q1 and Q2 will take seconds to run. Q3 will take less than half a minute. Q4 will take around a minute. To run with your own data: python lab7_q2_huffman.py myfile.txt, python lab7_q3_graphs.py mygraph.txt 0, python lab7_q1_greedy.py my_activities.txt.