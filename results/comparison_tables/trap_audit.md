# Hostile Traps Audit (Cases 46–49)

| Case ID | Trap Name | Target Module | Primary Outcome | Baseline Outcome | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 66-46 | Dock-Order Monotone Crates | A (Inventory) & I (Serials) | DP Value=50572 (796.69 ms), Karatsuba=156.80 ms | Greedy=50572, GradeSchool=700.62 ms | Monotone 1,600 crates solved cleanly |
| 66-47 | Best-Looking-Crate | A (0/1 Knapsack DP) | DP Value=96 (wt=20/20) | Greedy Value=55 (57.29%) | Greedy trapped <= 60%; DP optimal |
| 66-48 | Shortest-Looks-Cheapest | B (Dijkstra vs BFS) | Dijkstra Cost Sum=12 (9.40 ms) | BFS Cost Sum=134 (11.17x) | BFS incurs 11.17x penalty; Dijkstra optimal |
| 66-49 | Near-Miss 60k Log | E (KMP & Huffman) | KMP=90.76 ms, Matches=119942, Huffman=60000 bits | Naive=456.67 ms, Fixed-6bit=360000 bits | KMP linear vs Naive; Huffman saves 83.33% |
