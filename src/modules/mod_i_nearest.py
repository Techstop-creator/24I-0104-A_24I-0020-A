"""
LIFELINE Module I: Nearest Sites & Checksums (Closest Pair D&C & Karatsuba Multiplication)

Author: Muhammad Harris (24I-0020) | Section AI-A | BS Artificial Intelligence
Course: Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)

Implements:
- Subproblem 1 (Closest Pair of Sites — Minimum Squared Euclidean Distance):
  - Primary: Divide & Conquer Closest Pair in O(n log n) using exact integer
    coordinate arithmetic (zero floating-point precision loss).
  - Baseline: All-pairs O(n^2) brute-force search.
- Subproblem 2 (Long-Number Checksums built from crate serials):
  - Primary: Base-10^4 limb Karatsuba recursive multiplication in O(D^1.585).
  - Baseline: Explicit O(D^2) grade-school long multiplication over base-10^4 limbs.
"""

BASE = 10000
BASE_DIGITS = 4
KARATSUBA_THRESHOLD = 16


# ---------------------------------------------------------------------------
# Subproblem 1: Closest Pair of Sites
# ---------------------------------------------------------------------------

def _sq_dist(p1: tuple[int, int, int], p2: tuple[int, int, int]) -> int:
    """Return exact integer squared Euclidean distance between (x, y, site_no) tuples."""
    dx = p1[0] - p2[0]
    dy = p1[1] - p2[1]
    return dx * dx + dy * dy


def _closest_pair_bruteforce(pts: list[tuple[int, int, int]]) -> tuple[int, tuple[int, int]]:
    """Find closest pair among points (x, y, site_no) in O(n^2)."""
    n = len(pts)
    if n < 2:
        return 0, (0, 0)
    best_d2 = _sq_dist(pts[0], pts[1])
    best_pair = tuple(sorted((pts[0][2], pts[1][2])))

    for i in range(n):
        pi = pts[i]
        for j in range(i + 1, n):
            pj = pts[j]
            d2 = _sq_dist(pi, pj)
            pair = tuple(sorted((pi[2], pj[2])))
            if d2 < best_d2 or (d2 == best_d2 and pair < best_pair):
                best_d2 = d2
                best_pair = pair
    return best_d2, best_pair


def _closest_pair_dc(px: list[tuple[int, int, int]], py: list[tuple[int, int, int]]) -> tuple[int, tuple[int, int]]:
    """Recursive Divide & Conquer closest pair on x-sorted and y-sorted point lists."""
    n = len(px)
    if n <= 3:
        return _closest_pair_bruteforce(px)

    mid = n // 2
    mid_pt = px[mid]
    mid_x = mid_pt[0]

    lx = px[:mid]
    rx = px[mid:]
    left_ids = {p[2] for p in lx}

    ly = []
    ry = []
    for p in py:
        if p[2] in left_ids:
            ly.append(p)
        else:
            ry.append(p)

    d_left, pair_left = _closest_pair_dc(lx, ly)
    d_right, pair_right = _closest_pair_dc(rx, ry)

    if d_left < d_right or (d_left == d_right and pair_left < pair_right):
        best_d2, best_pair = d_left, pair_left
    else:
        best_d2, best_pair = d_right, pair_right

    # Strip points strictly within horizontal distance sqrt(best_d2), checked in integer math.
    strip = [p for p in py if (p[0] - mid_x) ** 2 <= best_d2]
    s_len = len(strip)
    for i in range(s_len):
        pi = strip[i]
        for j in range(i + 1, min(i + 8, s_len)):
            pj = strip[j]
            dy = pj[1] - pi[1]
            if dy * dy > best_d2:
                break
            d2 = _sq_dist(pi, pj)
            pair = tuple(sorted((pi[2], pj[2])))
            if d2 < best_d2 or (d2 == best_d2 and pair < best_pair):
                best_d2 = d2
                best_pair = pair

    return best_d2, best_pair


def solve_closest_pair_dc(sites: list[dict]) -> tuple[int, tuple[int, int]]:
    """Solve closest pair of sites in O(n log n) via Divide & Conquer."""
    pts = [(int(s["x"]), int(s["y"]), int(s["site_no"])) for s in sites]
    if len(pts) < 2:
        return 0, (0, 0)
    px = sorted(pts, key=lambda p: (p[0], p[1], p[2]))
    py = sorted(pts, key=lambda p: (p[1], p[0], p[2]))
    return _closest_pair_dc(px, py)


def solve_closest_pair_bruteforce(sites: list[dict]) -> tuple[int, tuple[int, int]]:
    """Solve closest pair of sites in O(n^2) via all-pairs search."""
    pts = [(int(s["x"]), int(s["y"]), int(s["site_no"])) for s in sites]
    return _closest_pair_bruteforce(pts)


# ---------------------------------------------------------------------------
# Subproblem 2: Long-Number Multiplication (Karatsuba vs Grade-School)
# ---------------------------------------------------------------------------

def _str_to_limbs(num_str: str) -> list[int]:
    """Convert decimal string into little-endian base-10000 limb list."""
    s = num_str.lstrip("0") or "0"
    limbs = []
    for i in range(len(s), 0, -BASE_DIGITS):
        start = max(0, i - BASE_DIGITS)
        limbs.append(int(s[start:i]))
    return limbs


def _limbs_to_str(limbs: list[int]) -> str:
    """Normalize little-endian base-10000 limb list and convert to decimal string."""
    n = len(limbs)
    while n > 1 and limbs[n - 1] == 0:
        n -= 1
    if n == 0:
        return "0"
    parts = [str(limbs[n - 1])]
    for i in range(n - 2, -1, -1):
        parts.append(f"{limbs[i]:04d}")
    return "".join(parts)


def _normalize(limbs: list[int]) -> list[int]:
    """Propagate carries and strip trailing zero limbs."""
    res = list(limbs)
    carry = 0
    for i in range(len(res)):
        val = res[i] + carry
        res[i] = val % BASE
        carry = val // BASE
    while carry:
        res.append(carry % BASE)
        carry //= BASE
    while len(res) > 1 and res[-1] == 0:
        res.pop()
    return res


def _add_limbs(a: list[int], b: list[int]) -> list[int]:
    """Add two little-endian limb arrays."""
    la, lb = len(a), len(b)
    n = max(la, lb)
    res = [0] * (n + 1)
    carry = 0
    for i in range(n):
        s = carry + (a[i] if i < la else 0) + (b[i] if i < lb else 0)
        if s >= BASE:
            res[i] = s - BASE
            carry = 1
        else:
            res[i] = s
            carry = 0
    if carry:
        res[n] = carry
    while len(res) > 1 and res[-1] == 0:
        res.pop()
    return res


def _sub_limbs(a: list[int], b: list[int]) -> list[int]:
    """Subtract non-negative limb array b from a (requires a >= b)."""
    la, lb = len(a), len(b)
    res = [0] * la
    borrow = 0
    for i in range(la):
        diff = a[i] - borrow - (b[i] if i < lb else 0)
        if diff < 0:
            diff += BASE
            borrow = 1
        else:
            borrow = 0
        res[i] = diff
    while len(res) > 1 and res[-1] == 0:
        res.pop()
    return res


def _grade_school_limbs(a: list[int], b: list[int]) -> list[int]:
    """Explicit O(n^2) grade-school long multiplication over base-10000 limbs."""
    if (len(a) == 1 and a[0] == 0) or (len(b) == 1 and b[0] == 0):
        return [0]
    la, lb = len(a), len(b)
    res = [0] * (la + lb)
    for i in range(la):
        ai = a[i]
        if ai == 0:
            continue
        carry = 0
        for j in range(lb):
            prod = res[i + j] + ai * b[j] + carry
            res[i + j] = prod % BASE
            carry = prod // BASE
        if carry:
            res[i + lb] += carry
    return _normalize(res)


def _karatsuba_limbs(a: list[int], b: list[int]) -> list[int]:
    """Recursive Karatsuba multiplication O(D^1.585) over base-10000 limbs."""
    la, lb = len(a), len(b)
    if la < KARATSUBA_THRESHOLD or lb < KARATSUBA_THRESHOLD:
        return _grade_school_limbs(a, b)

    m = max(la, lb) // 2
    a_low = a[:m] if m < la else a
    a_high = a[m:] if m < la else [0]
    b_low = b[:m] if m < lb else b
    b_high = b[m:] if m < lb else [0]

    while len(a_low) > 1 and a_low[-1] == 0:
        a_low.pop()
    while len(b_low) > 1 and b_low[-1] == 0:
        b_low.pop()

    z0 = _karatsuba_limbs(a_low, b_low)
    z2 = _karatsuba_limbs(a_high, b_high)
    z1_sum = _karatsuba_limbs(_add_limbs(a_low, a_high), _add_limbs(b_low, b_high))
    z1 = _sub_limbs(_sub_limbs(z1_sum, z2), z0)

    total_len = max(len(z0), len(z1) + m, len(z2) + 2 * m) + 1
    res = [0] * total_len
    for i, val in enumerate(z0):
        res[i] += val
    for i, val in enumerate(z1):
        res[i + m] += val
    for i, val in enumerate(z2):
        res[i + 2 * m] += val

    return _normalize(res)


def _build_serial_numbers(crates: list[dict]) -> tuple[str, str]:
    """Build two long decimal numbers by splitting sorted crate serials into halves."""
    if not crates:
        return "0", "0"
    ordered = sorted(crates, key=lambda c: int(c["crate_id"]))
    serials = [str(c["serial"]) for c in ordered]
    if len(serials) == 1:
        return serials[0], "1"
    mid = len(serials) // 2
    num_a = "".join(serials[:mid])
    num_b = "".join(serials[mid:])
    return num_a, num_b


def multiply_karatsuba(num_a: str, num_b: str) -> str:
    """Multiply two arbitrary-precision decimal strings via Karatsuba."""
    limbs_a = _str_to_limbs(num_a)
    limbs_b = _str_to_limbs(num_b)
    return _limbs_to_str(_karatsuba_limbs(limbs_a, limbs_b))


def multiply_grade_school(num_a: str, num_b: str) -> str:
    """Multiply two arbitrary-precision decimal strings via O(D^2) grade-school."""
    limbs_a = _str_to_limbs(num_a)
    limbs_b = _str_to_limbs(num_b)
    return _limbs_to_str(_grade_school_limbs(limbs_a, limbs_b))


# ---------------------------------------------------------------------------
# Public Module Interface
# ---------------------------------------------------------------------------

def solve_primary(case_data: dict) -> dict:
    """Run Divide & Conquer Closest Pair and Karatsuba Long-Integer Checksum."""
    sites = case_data.get("sites", [])
    crates = case_data.get("crates", [])

    min_sq_dist, closest_pair = solve_closest_pair_dc(sites)
    num_a, num_b = _build_serial_numbers(crates)
    product_str = multiply_karatsuba(num_a, num_b)

    return {
        "min_sq_dist": min_sq_dist,
        "closest_pair": closest_pair,
        "digits_a": len(num_a),
        "digits_b": len(num_b),
        "product_digits": len(product_str),
        "product_prefix": product_str[:24],
        "product_str": product_str,
        "method": "ClosestPair-D&C + Karatsuba",
    }


def solve_baseline(case_data: dict) -> dict:
    """Run Brute-Force O(n^2) Closest Pair and O(D^2) Grade-School Multiplication."""
    sites = case_data.get("sites", [])
    crates = case_data.get("crates", [])

    min_sq_dist, closest_pair = solve_closest_pair_bruteforce(sites)
    num_a, num_b = _build_serial_numbers(crates)
    product_str = multiply_grade_school(num_a, num_b)

    return {
        "min_sq_dist": min_sq_dist,
        "closest_pair": closest_pair,
        "digits_a": len(num_a),
        "digits_b": len(num_b),
        "product_digits": len(product_str),
        "product_prefix": product_str[:24],
        "product_str": product_str,
        "method": "BruteForce-O(n^2) + GradeSchool-O(D^2)",
    }


def run(case_data: dict) -> dict:
    """Execute primary and baseline solvers for Module I and verify exact equivalence."""
    primary = solve_primary(case_data)
    baseline = solve_baseline(case_data)

    pair_match = (
        primary["min_sq_dist"] == baseline["min_sq_dist"]
        and primary["closest_pair"] == baseline["closest_pair"]
    )
    product_match = primary["product_str"] == baseline["product_str"]

    return {
        "module": "I",
        "primary": primary,
        "baseline": baseline,
        "summary": {
            "min_sq_dist": primary["min_sq_dist"],
            "closest_pair": primary["closest_pair"],
            "digits_a": primary["digits_a"],
            "digits_b": primary["digits_b"],
            "product_digits": primary["product_digits"],
            "pair_match": pair_match,
            "product_match": product_match,
        },
    }
