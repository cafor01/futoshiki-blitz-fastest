"""Deterministic bit-domain Futoshiki solver; Python 3.13 standard library."""

import os


_CACHE = {}


def geometry(n):
    cached = _CACHE.get(n)
    if cached is not None:
        return cached
    size = n * n
    full = (1 << n) - 1
    units = [tuple(range(r * n, (r + 1) * n)) for r in range(n)]
    units += [tuple(range(c, size, n)) for c in range(n)]
    peers = []
    unitbits = []
    for x in range(size):
        r, c = divmod(x, n)
        peers.append(tuple(y for y in units[r] + units[n + c] if y != x))
        unitbits.append((1 << r) | (1 << (n + c)))
    smaller = [0] + [(1 << (m.bit_length() - 1)) - 1 for m in range(1, full + 1)]
    larger = [0] + [full ^ ((m & -m) * 2 - 1) for m in range(1, full + 1)]
    counts = [m.bit_count() for m in range(full + 1)]
    cached = (size, full, units, peers, unitbits, smaller, larger, counts)
    _CACHE[n] = cached
    return cached


def solve(n, givens, edges):
    size, full, units, peers, unitbits, smaller, larger, counts = geometry(n)
    if edges:
        successors = [[] for _ in range(size)]
        predecessors = [[] for _ in range(size)]
        indegree = [0] * size
        for a, b in edges:
            successors[a].append(b)
            predecessors[b].append(a)
            indegree[b] += 1

        # Longest paths through the inequality DAG bound values before search.
        order = [x for x in range(size) if not indegree[x]]
        lower = [1] * size
        for a in order:
            bound = lower[a] + 1
            for b in successors[a]:
                if lower[b] < bound:
                    lower[b] = bound
                indegree[b] -= 1
                if not indegree[b]:
                    order.append(b)
        if len(order) != size:
            raise ValueError("cyclic inequalities")
        upper = [n] * size
        for b in reversed(order):
            bound = upper[b] - 1
            for a in predecessors[b]:
                if upper[a] > bound:
                    upper[a] = bound
    else:
        lower = [1] * size
        upper = [n] * size
    domains = []
    for x, given in enumerate(givens):
        if lower[x] > upper[x]:
            raise ValueError("inconsistent inequality chain")
        mask = ((1 << upper[x]) - 1) ^ ((1 << (lower[x] - 1)) - 1)
        if given:
            mask &= 1 << (given - 1)
        if not mask:
            raise ValueError("inconsistent given")
        domains.append(mask)

    def propagate(d, queue):
        # Only the latest domain matters when a queued cell changes again.
        queued = [False] * size
        for x in queue:
            queued[x] = True
        dirty = 0
        while True:
            while queue:
                x = queue.pop()
                queued[x] = False
                mask = d[x]
                dirty |= unitbits[x]
                if not mask & (mask - 1):
                    keep = full ^ mask
                    for y in peers[x]:
                        old = d[y]
                        new = old & keep
                        if new != old:
                            if not new:
                                return False
                            d[y] = new
                            if not queued[y]:
                                queued[y] = True
                                queue.append(y)
                if neighbors := successors[x]:
                    keep = larger[mask]
                    for y in neighbors:
                        old = d[y]
                        new = old & keep
                        if new != old:
                            if not new:
                                return False
                            d[y] = new
                            if not queued[y]:
                                queued[y] = True
                                queue.append(y)
                if neighbors := predecessors[x]:
                    keep = smaller[mask]
                    for y in neighbors:
                        old = d[y]
                        new = old & keep
                        if new != old:
                            if not new:
                                return False
                            d[y] = new
                            if not queued[y]:
                                queued[y] = True
                                queue.append(y)
            if not dirty:
                return True
            pending = dirty
            dirty = 0
            while pending:
                bit = pending & -pending
                pending ^= bit
                unit = units[bit.bit_length() - 1]
                seen = twice = openbits = 0
                for x in unit:
                    mask = d[x]
                    twice |= seen & mask
                    seen |= mask
                    if mask & (mask - 1):
                        openbits |= mask
                if seen != full:
                    return False
                # Unique values already fixed in singleton cells need no scan.
                unique = openbits & ~twice
                if unique:
                    for x in unit:
                        mask = d[x]
                        forced = mask & unique
                        if forced and forced != mask:
                            if forced & (forced - 1):
                                return False
                            d[x] = forced
                            if not queued[x]:
                                queued[x] = True
                                queue.append(x)

    if not edges:
        # Pure Latin puzzles avoid graph allocation and per-cell edge checks.
        def propagate(d, queue):
            queued = [False] * size
            for x in queue:
                queued[x] = True
            dirty = 0
            while True:
                while queue:
                    x = queue.pop()
                    queued[x] = False
                    mask = d[x]
                    dirty |= unitbits[x]
                    if not mask & (mask - 1):
                        keep = full ^ mask
                        for y in peers[x]:
                            old = d[y]
                            new = old & keep
                            if new != old:
                                if not new:
                                    return False
                                d[y] = new
                                if not queued[y]:
                                    queued[y] = True
                                    queue.append(y)
                if not dirty:
                    return True
                pending = dirty
                dirty = 0
                while pending:
                    bit = pending & -pending
                    pending ^= bit
                    unit = units[bit.bit_length() - 1]
                    seen = twice = openbits = 0
                    for x in unit:
                        mask = d[x]
                        twice |= seen & mask
                        seen |= mask
                        if mask & (mask - 1):
                            openbits |= mask
                    if seen != full:
                        return False
                    unique = openbits & ~twice
                    if unique:
                        for x in unit:
                            mask = d[x]
                            forced = mask & unique
                            if forced and forced != mask:
                                if forced & (forced - 1):
                                    return False
                                d[x] = forced
                                if not queued[x]:
                                    queued[x] = True
                                    queue.append(x)

    def search(d, queue):
        if not propagate(d, queue):
            return None
        best = -1
        width = n + 1
        for x, mask in enumerate(d):
            count = counts[mask]
            if 1 < count < width:
                best, width = x, count
                if count == 2:
                    break
        if best < 0:
            return d
        choices = d[best]
        while choices:
            value = choices & -choices
            choices ^= value
            child = d.copy()
            child[best] = value
            result = search(child, [best])
            if result is not None:
                return result
        return None

    result = search(domains, list(range(size)))
    if result is None:
        raise ValueError("puzzle has no solution")
    return [mask.bit_length() for mask in result]


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    filename = next(name for name in os.listdir(input_dir) if name.endswith(".in"))
    with open(os.path.join(input_dir, filename), "rb") as source:
        tokens = iter(map(int, source.read().split()))
    lines = []
    for _ in range(next(tokens)):
        n, k = next(tokens), next(tokens)
        givens = [next(tokens) for _ in range(n * n)]
        edges = []
        for _ in range(k):
            r1, c1, r2, c2 = next(tokens), next(tokens), next(tokens), next(tokens)
            edges.append((r1 * n + c1, r2 * n + c2))
        grid = solve(n, givens, edges)
        for r in range(0, n * n, n):
            lines.append(" ".join(map(str, grid[r:r + n])))
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, filename[:-3] + ".out"), "w", encoding="ascii", newline="\n") as target:
        target.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
