import sys

sys.setrecursionlimit(10000)


def solve_one(universe, raw_sets):
    """Exact minimum set cover; universe <= 40, at most 64 subsets."""
    if universe == 0:
        return 0
    full = (1 << universe) - 1

    # Deduplicate, drop empty sets, keep only maximal (non-dominated) sets:
    # a set contained in another can never be strictly better.
    seen = set()
    sets = []
    for s in raw_sets:
        s &= full
        if s and s not in seen:
            seen.add(s)
            sets.append(s)
    sets.sort(key=lambda s: -s.bit_count())
    kept = []
    for s in sets:
        dominated = False
        for k in kept:
            if s | k == k:
                dominated = True
                break
        if not dominated:
            kept.append(s)
    sets = kept

    union = 0
    for s in sets:
        union |= s
    if union != full:
        return -1

    # Element -> covering sets.
    elem_sets = [[] for _ in range(universe)]
    for s in sets:
        m = s
        while m:
            b = m & -m
            elem_sets[b.bit_length() - 1].append(s)
            m ^= b

    # Essential elements: an element covered by a single set forces that set.
    forced = 0
    remaining = full
    forced_sets = set()
    for e in range(universe):
        if len(elem_sets[e]) == 1:
            forced_sets.add(elem_sets[e][0])
    for s in forced_sets:
        if s & remaining:
            forced += 1
            remaining &= ~s
    if not remaining:
        return forced

    # Dominated elements: if every set covering e also covers f, then f
    # needs no separate attention -- covering e covers f automatically.
    # Removing such f (sequentially, so equivalence cycles keep one
    # representative) shrinks the universe the search must cover.
    for e in range(universe):
        if not (remaining >> e) & 1:
            continue
        implied = remaining
        for s in elem_sets[e]:
            implied &= s
            if implied == (1 << e):
                break
        remaining &= ~(implied & ~(1 << e))
    if not remaining:
        return forced

    # Restrict everything to the still-uncovered elements.
    sets = [s & remaining for s in sets]
    sets = [s for s in sets if s]
    seen = set()
    uniq = []
    for s in sets:
        if s not in seen:
            seen.add(s)
            uniq.append(s)
    sets = uniq
    sets.sort(key=lambda s: -s.bit_count())
    kept = []
    for s in sets:
        dominated = False
        for k in kept:
            if s | k == k:
                dominated = True
                break
        if not dominated:
            kept.append(s)
    sets = kept

    elem_sets = [[] for _ in range(universe)]
    for s in sets:
        m = s
        while m:
            b = m & -m
            elem_sets[b.bit_length() - 1].append(s)
            m ^= b
    degree = [len(elem_sets[e]) for e in range(universe)]

    # Rarity weight per set, used only to break candidate ties.
    set_weight = {}
    for s in sets:
        w = 0.0
        m = s
        while m:
            b = m & -m
            w += 1.0 / degree[b.bit_length() - 1]
            m ^= b
        set_weight[s] = w

    # Upper bounds: plain greedy and rarity-weighted greedy.
    def greedy(weighted):
        uncovered = remaining
        count = 0
        while uncovered:
            best = None
            best_value = -1.0
            for s in sets:
                r = s & uncovered
                if not r:
                    continue
                if weighted:
                    value = 0.0
                    m = r
                    while m:
                        b = m & -m
                        value += 1.0 / degree[b.bit_length() - 1]
                        m ^= b
                else:
                    value = r.bit_count()
                if value > best_value:
                    best_value = value
                    best = s
            uncovered &= ~best
            count += 1
        return count

    upper = min(greedy(False), greedy(True))

    # Packing lower bound data: compat[e] = union of sets covering e.
    # Elements picked greedily so that no single set covers two of them
    # each need a distinct set.
    compat = []
    for e in range(universe):
        c = 0
        for s in elem_sets[e]:
            c |= s
        compat.append(c)
    pack_order = sorted(
        (e for e in range(universe) if remaining >> e & 1),
        key=lambda e: compat[e].bit_count(),
    )
    pack_tuples = [(1 << e, compat[e]) for e in pack_order]

    def packing_bound(mask):
        count = 0
        m = mask
        for bit, cm in pack_tuples:
            if m & bit:
                count += 1
                m &= ~cm
                if not m:
                    break
        return count

    max_size = max(s.bit_count() for s in sets)
    lower = max(
        (remaining.bit_count() + max_size - 1) // max_size,
        packing_bound(remaining),
    )
    if lower >= upper:
        return forced + upper

    # Branch on the uncovered element with the fewest covering sets
    # (static degree, so the order can be precomputed).
    mrv_tuples = [
        (1 << e, elem_sets[e])
        for e in sorted(
            (e for e in range(universe) if remaining >> e & 1),
            key=lambda e: degree[e],
        )
    ]

    # Iterative-deepening decision search: can mask be covered with
    # `budget` sets? failed[mask] = largest budget proven insufficient.
    failed = {}

    def can(mask, budget, sets=sets, failed=failed,
            pack_tuples=pack_tuples, mrv_tuples=mrv_tuples,
            set_weight=set_weight):
        if not mask:
            return True
        if budget <= 0:
            return False
        known = failed.get(mask)
        if known is not None and known >= budget:
            return False
        # Top-budget gains bound: even the `budget` sets gaining the most
        # new elements must together reach every uncovered element.
        gains = [(s & mask).bit_count() for s in sets]
        gains.sort(reverse=True)
        if sum(gains[:budget]) < mask.bit_count():
            if known is None or budget > known:
                failed[mask] = budget
            return False
        # Packing bound.
        count = 0
        m = mask
        for bit, cm in pack_tuples:
            if m & bit:
                count += 1
                if count > budget:
                    if known is None or budget > known:
                        failed[mask] = budget
                    return False
                m &= ~cm
                if not m:
                    break
        # Candidates: sets covering the most-constrained uncovered element,
        # largest gain first, rarity weight breaking ties; drop candidates
        # dominated (on this mask) by an earlier candidate.
        candidates = None
        for bit, covering in mrv_tuples:
            if mask & bit:
                candidates = covering
                break
        ranked = []
        for s in candidates:
            r = s & mask
            ranked.append((r.bit_count(), set_weight[s], r))
        ranked.sort(key=lambda item: (-item[0], -item[1]))
        kept_masks = []
        for _, _, r in ranked:
            dominated = False
            for k in kept_masks:
                if r | k == k:
                    dominated = True
                    break
            if not dominated:
                kept_masks.append(r)
        for r in kept_masks:
            if can(mask & ~r, budget - 1):
                return True
        if known is None or budget > known:
            failed[mask] = budget
        return False

    for budget in range(lower, upper):
        if can(remaining, budget):
            return forced + budget
    return forced + upper


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 0
    cases = data[pos]
    pos += 1
    out = []
    for _ in range(cases):
        if pos + 1 >= len(data):
            break
        universe = data[pos]
        count = data[pos + 1]
        pos += 2
        raw_sets = []
        for _ in range(count):
            if pos >= len(data):
                break
            k = data[pos]
            pos += 1
            mask = 0
            for _ in range(k):
                if pos >= len(data):
                    break
                e = data[pos]
                pos += 1
                if 0 <= e < universe:
                    mask |= 1 << e
            raw_sets.append(mask)
        out.append(str(solve_one(universe, raw_sets)))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
