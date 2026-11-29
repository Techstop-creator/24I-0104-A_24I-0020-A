# LIFELINE Phase 2: Command Engine Prediction & Decision Log (`prediction_log.md`)

**Course:** Design and Analysis of Algorithms | FAST-NUCES Islamabad  
**Degree:** BS Artificial Intelligence (AI) | **Section:** AI-A | **Group:** 66  
**Team Members:** Irtaza Shahid (`24I-0104`) & Muhammad Harris (`24I-0020`)  
**Dataset:** `cases.xlsx` (50 deterministic relief scenarios, seed `66`)  

---

## 1. Campaign-Wide Verification Summary

- **Total Cases Processed:** `50 / 50` (450 module executions per primary/baseline pass)
- **Tier-S Exact Claim Verification:** `80 / 80` exact matches across Modules A (`cargo_opt`), C (`window_count_opt` & `window_value_opt`), G (`drum_opt`), and H (`tour_opt` & `cover_min`)
- **3-SAT Satisfiability (DPLL):** `50 / 50` cases solved and verified against all safety clauses
- **Rations Subset Sum (Bitset DP):** `50 / 50` exact targets matched
- **Module I Parity (Closest Pair D&C & Karatsuba == Brute Force & Grade-School):** `50 / 50` exact agreements
- **Aggregate Unperturbed Engine Runtime (All 50 Cases × 9 Modules):** Primary `9.22 s` vs. Baselines `5.17 s`

---

## 2. Per-Case Decision & Prediction Matrix (Cases `66-00` to `66-49`)

| Case ID | Tier | Scenario | Mod A: DP / Greedy | Mod B: Dijk / BFS Cost (Reach Base->End) | Mod C: Win DP / EFT | Mod D: MaxWait | Mod E: ED (Huff Save) | Mod F: MST / BFS Cable | Mod G: Mat Sav / Drum DP | Mod H: SAT / Rat / TSP (Base) / VC (2App) | Mod I: MinSqDist (Digits) |
| :--- | :---: | :--- | :--- | :--- | :--- | ---: | :--- | :--- | :--- | :--- | :--- |
| `66-00` | S | Delta Flood | 96 / 55 | 59 / 224 (12->10) | 612 / 577 | 24 | 4 (13.8%) | 193 / 308 | 23.9% / 63 | Y/Y/2888(2982)/2(4) | 9333 (80d) |
| `66-01` | S | Mountain Earthquake | 96 / 55 | 71 / 129 (12->9) | 383 / 355 | 8 | 4 (13.3%) | 261 / 379 | 23.5% / 72 | Y/Y/2594(2594)/2(4) | 6890 (80d) |
| `66-02` | S | Coastal Cyclone | 96 / 55 | 131 / 229 (8->3) | 186 / 186 | 24 | 3 (15.8%) | 149 / 219 | 0.0% / 71 | Y/Y/3046(3048)/2(4) | 8125 (80d) |
| `66-03` | S | Urban Flash Flood | 96 / 55 | 70 / 188 (11->7) | 327 / 233 | 24 | 4 (14.3%) | 218 / 343 | 45.2% / 93 | Y/Y/2808(2940)/3(6) | 24625 (80d) |
| `66-04` | S | Landslide Corridor | 96 / 55 | 79 / 79 (9->1) | 362 / 299 | 15 | 3 (13.2%) | 202 / 202 | 47.1% / 141 | Y/Y/3132(3158)/4(6) | 5794 (80d) |
| `66-05` | S | Outbreak Camp | 96 / 55 | 62 / 191 (8->4) | 353 / 322 | 14 | 2 (25.5%) | 160 / 242 | 22.3% / 83 | Y/Y/2202(2218)/5(10) | 2845 (80d) |
| `66-06` | S | Delta Flood | 589 / 589 | 121 / 125 (9->1) | 296 / 107 | 25 | 3 (13.0%) | 173 / 205 | 86.8% / 90 | Y/Y/2246(2246)/2(4) | 9677 (128d) |
| `66-07` | S | Mountain Earthquake | 531 / 518 | 56 / 81 (8->7) | 652 / 618 | 14 | 3 (14.8%) | 173 / 218 | 47.1% / 69 | Y/Y/4094(4094)/3(4) | 34576 (136d) |
| `66-08` | S | Coastal Cyclone | 192 / 173 | 67 / 67 (8->5) | 162 / 135 | 13 | 2 (16.1%) | 180 / 235 | 78.4% / 117 | Y/Y/2142(2142)/2(4) | 13940 (64d) |
| `66-09` | S | Urban Flash Flood | 622 / 622 | 81 / 81 (12->12) | 619 / 410 | 23 | 3 (13.2%) | 251 / 453 | 74.0% / 98 | Y/Y/3392(3392)/4(8) | 68872 (128d) |
| `66-10` | S | Landslide Corridor | 676 / 676 | 94 / 94 (8->2) | 528 / 456 | 32 | 3 (13.3%) | 206 / 206 | 59.0% / 79 | Y/Y/3394(3394)/2(4) | 4573 (144d) |
| `66-11` | S | Outbreak Camp | 529 / 529 | 93 / 93 (9->4) | 475 / 411 | 23 | 4 (26.3%) | 247 / 285 | 81.2% / 72 | Y/Y/3094(3094)/2(4) | 13968 (87d) |
| `66-12` | S | Delta Flood | 493 / 492 | 128 / 147 (10->2) | 613 / 613 | 10 | 2 (14.5%) | 247 / 391 | 90.6% / 61 | Y/Y/3384(3706)/3(6) | 8530 (136d) |
| `66-13` | S | Mountain Earthquake | 690 / 679 | 132 / 132 (11->8) | 219 / 173 | 15 | 4 (13.4%) | 277 / 277 | 75.1% / 228 | Y/Y/3758(3990)/3(6) | 12905 (159d) |
| `66-14` | S | Coastal Cyclone | 392 / 392 | 134 / 134 (9->1) | 193 / 187 | 22 | 3 (15.9%) | 243 / 342 | 77.4% / 96 | Y/Y/3906(4380)/3(6) | 20173 (80d) |
| `66-15` | S | Urban Flash Flood | 300 / 300 | 92 / 92 (8->8) | 633 / 607 | 14 | 2 (13.3%) | 179 / 313 | 13.8% / 136 | Y/Y/3534(3550)/2(4) | 13745 (80d) |
| `66-16` | S | Landslide Corridor | 597 / 595 | 219 / 219 (11->5) | 368 / 278 | 19 | 3 (13.4%) | 316 / 316 | 74.3% / 115 | Y/Y/4268(5136)/3(6) | 48497 (136d) |
| `66-17` | S | Outbreak Camp | 556 / 531 | 172 / 176 (11->10) | 350 / 269 | 10 | 4 (30.4%) | 227 / 277 | 58.0% / 131 | Y/Y/2248(2248)/2(4) | 3620 (143d) |
| `66-18` | S | Delta Flood | 422 / 414 | 123 / 153 (12->3) | 327 / 244 | 7 | 4 (13.6%) | 327 / 457 | 0.0% / 80 | Y/Y/3696(3880)/2(4) | 11866 (111d) |
| `66-19` | S | Mountain Earthquake | 454 / 454 | 113 / 113 (8->1) | 517 / 438 | 4 | 5 (13.3%) | 182 / 182 | 0.0% / 102 | Y/Y/3088(3088)/3(4) | 90770 (96d) |
| `66-20` | M | Coastal Cyclone | 2831 / 2813 | 248 / 264 (45->1) | 236 / 157 | 372 | 12 (15.0%) | 1257 / 1412 | 74.8% / 313 | Y/Y/4278(5420)/2(4) | 7184 (647d) |
| `66-21` | M | Urban Flash Flood | 2207 / 2198 | 125 / 168 (39->37) | 1695 / 1340 | 461 | 14 (12.0%) | 934 / 1449 | 93.9% / 1056 | Y/Y/3424(3650)/12(20) | 5785 (536d) |
| `66-22` | M | Landslide Corridor | 2078 / 2070 | 262 / 262 (40->2) | 1648 / 1279 | 279 | 10 (12.2%) | 1197 / 1197 | 92.3% / 1792 | Y/Y/3932(4666)/9(18) | 7225 (560d) |
| `66-23` | M | Outbreak Camp | 2796 / 2796 | 225 / 265 (40->1) | 1745 / 1540 | 513 | 13 (26.0%) | 938 / 1180 | 95.1% / 1739 | Y/Y/3862(3874)/9(16) | 1924 (584d) |
| `66-24` | M | Delta Flood | 2267 / 2248 | 138 / 138 (46->4) | 1853 / 1362 | 457 | 11 (12.0%) | 1131 / 1445 | 78.4% / 725 | Y/Y/2830(2830)/2(4) | 289 (576d) |
| `66-25` | M | Mountain Earthquake | 2462 / 2456 | 131 / 131 (47->10) | 1932 / 1492 | 359 | 13 (12.1%) | 1326 / 1517 | 85.1% / 1211 | Y/Y/3358(3358)/4(8) | 9533 (568d) |
| `66-26` | M | Coastal Cyclone | 1820 / 1802 | 299 / 299 (36->1) | 232 / 214 | 398 | 17 (15.0%) | 910 / 1066 | 97.4% / 1117 | Y/Y/4330(4774)/8(16) | 13369 (360d) |
| `66-27` | M | Urban Flash Flood | 1949 / 1932 | 245 / 329 (37->34) | 1469 / 891 | 346 | 9 (12.2%) | 793 / 1118 | 94.9% / 704 | Y/Y/3620(3866)/10(18) | 257 (408d) |
| `66-28` | M | Landslide Corridor | 2582 / 2575 | 312 / 312 (50->4) | 1148 / 689 | 332 | 14 (12.0%) | 1572 / 1572 | 96.6% / 1033 | Y/Y/3250(4226)/6(12) | 853 (624d) |
| `66-29` | M | Outbreak Camp | 2413 / 2413 | 195 / 195 (40->1) | 1644 / 1320 | 525 | 7 (25.9%) | 1113 / 1274 | 94.2% / 904 | Y/Y/4554(5284)/2(4) | 505 (472d) |
| `66-30` | M | Delta Flood | 1792 / 1783 | 315 / 337 (56->11) | 1440 / 907 | 324 | 8 (11.9%) | 1424 / 1858 | 94.7% / 800 | Y/Y/4378(4842)/6(12) | 3341 (376d) |
| `66-31` | M | Mountain Earthquake | 2924 / 2924 | 184 / 184 (55->2) | 1650 / 1241 | 376 | 14 (12.0%) | 1508 / 1713 | 96.6% / 766 | Y/Y/3948(4784)/10(20) | 14225 (544d) |
| `66-32` | M | Coastal Cyclone | 2598 / 2598 | 244 / 283 (47->2) | 153 / 108 | 445 | 9 (15.0%) | 1171 / 1551 | 84.5% / 1075 | Y/Y/3084(4410)/8(16) | 2813 (648d) |
| `66-33` | M | Urban Flash Flood | 1754 / 1740 | 185 / 283 (36->29) | 1748 / 1404 | 483 | 9 (12.1%) | 708 / 1307 | 95.2% / 1292 | Y/Y/3870(3976)/4(8) | 8285 (440d) |
| `66-34` | M | Landslide Corridor | 2794 / 2787 | 377 / 377 (41->8) | 1396 / 1164 | 212 | 8 (12.0%) | 1245 / 1245 | 94.1% / 1378 | Y/Y/4322(4768)/2(4) | 410 (583d) |
| `66-35` | M | Outbreak Camp | 3051 / 3044 | 233 / 260 (44->1) | 1626 / 1388 | 327 | 7 (26.7%) | 1129 / 1317 | 97.6% / 957 | Y/Y/3698(4730)/4(8) | 3845 (599d) |
| `66-36` | M | Delta Flood | 2638 / 2637 | 204 / 218 (49->10) | 1457 / 1290 | 251 | 14 (12.1%) | 1262 / 1591 | 84.7% / 648 | Y/Y/3738(3752)/9(18) | 3185 (592d) |
| `66-37` | M | Mountain Earthquake | 2597 / 2597 | 470 / 498 (43->1) | 1487 / 1113 | 332 | 11 (11.9%) | 1205 / 1362 | 95.8% / 857 | Y/Y/3944(4272)/9(18) | 4537 (528d) |
| `66-38` | M | Coastal Cyclone | 2255 / 2254 | 127 / 127 (40->6) | 164 / 132 | 414 | 17 (15.0%) | 1097 / 1196 | 93.3% / 1121 | Y/Y/3744(4070)/6(12) | 8221 (543d) |
| `66-39` | M | Urban Flash Flood | 2665 / 2651 | 187 / 228 (55->48) | 1730 / 1131 | 344 | 14 (12.1%) | 1167 / 1982 | 81.9% / 1197 | Y/Y/3612(4610)/3(6) | 6305 (648d) |
| `66-40` | L | Landslide Corridor | 18980 / 18980 | 3750 / 3750 (619->13) | 3827 / 2229 | 1933 | 51 (11.6%) | 18998 / 18998 | 97.8% / 13515 | Y/Y/15786(18582)/38(74) | 13 (4432d) |
| `66-41` | L | Outbreak Camp | 18741 / 18741 | 338 / 350 (627->1) | 3709 / 2754 | 1892 | 56 (25.9%) | 17360 / 20927 | 96.8% / 6205 | Y/Y/15078(17340)/48(86) | 10 (4279d) |
| `66-42` | L | Delta Flood | 24964 / 24964 | 327 / 384 (522->352) | 3856 / 3012 | 2261 | 41 (11.6%) | 14343 / 16893 | 97.1% / 5511 | Y/Y/14950(17814)/35(66) | 34 (5352d) |
| `66-43` | L | Mountain Earthquake | 23818 / 23816 | 666 / 704 (613->4) | 3680 / 2673 | 2508 | 45 (11.7%) | 18288 / 19062 | 96.8% / 9171 | Y/Y/16824(20142)/71(134) | 17 (4783d) |
| `66-44` | L | Coastal Cyclone | 19651 / 19651 | 480 / 497 (551->3) | 148 / 113 | 2066 | 47 (14.8%) | 14673 / 18490 | 95.7% / 6844 | Y/Y/15402(17924)/49(90) | 5 (4360d) |
| `66-45` | L | Urban Flash Flood | 23568 / 23561 | 398 / 406 (586->561) | 3520 / 2737 | 2072 | 52 (11.6%) | 14324 / 21049 | 88.4% / 7605 | Y/Y/16070(17814)/18(36) | 16 (4711d) |
| `66-46` | X | Landslide Corridor | 50572 / 50572 | 249 / 259 (614->200) | 3670 / 2827 | 2335 | 52 (11.6%) | 16117 / 20949 | 90.4% / 7440 | Y/Y/15240(16728)/71(126) | 18 (12799d) |
| `66-47` | X | Outbreak Camp | 96 / 55 | 486 / 582 (523->300) | 4027 / 3025 | 2663 | 51 (11.6%) | 15110 / 16706 | 77.7% / 7324 | Y/Y/15834(18056)/34(66) | 5 (95d) |
| `66-48` | X | Delta Flood | 24540 / 24536 | 12 / 134 (1600->924) | 3929 / 2949 | 1934 | 37 (11.6%) | 40715 / 40795 | 94.4% / 8492 | Y/Y/15138(18278)/31(62) | 5 (4935d) |
| `66-49` | X | Mountain Earthquake | 20458 / 20454 | 477 / 489 (562->11) | 3372 / 1878 | 2616 | 43 (83.3%) | 15966 / 17561 | 92.8% / 7846 | Y/Y/15084(17906)/22(44) | 1 (4168d) |

---

## 3. Hostile Trap Cases (`66-46` to `66-49`) Diagnostic Notes

- **Case `66-46` (Dock-Order Trap | Landslide Corridor):** 1,600 crates ordered monotonically in weight, value, expiry, serial, and ratio. 0/1 Knapsack DP evaluates optimal cargo value `50572` cleanly without recursion degradation; Karatsuba multiplies two 6,400-digit serial blocks into a `12799`-digit checksum identically to Grade-School.
- **Case `66-47` (Best-Looking-Crate Trap | Outbreak Camp):** Capacity `W=20`. Greedy density picks Crate 1 (`value=55`) and stalls; 0/1 Knapsack DP skips Crate 1 to achieve `96` (Greedy captures only `57.29%`).
- **Case `66-48` (Shortest-Looks-Cheapest Trap | Delta Flood):** 1,600-node network with a 600-road chain. Dijkstra finds target route sum `12` while BFS fewest-roads baseline suffers `134` (`11.17x` penalty).
- **Case `66-49` (Near-Miss Trap | Mountain Earthquake):** 60,000-symbol repeating log triggering worst-case backtracking in Naive pattern matching (`456.67 ms`), solved linearly by KMP (`119942` total overlapping matches verified). Single-symbol Huffman reduces transmission from `360,000` bits to `60,000` bits (`83.33%` savings).
