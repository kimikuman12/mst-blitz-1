import os
import sys

# Translates the input's separators (single space, LF) to commas so the
# whole file becomes a JSON array of integers in one C-level pass.
_TABLE = bytes.maketrans(b" \n", b",,")


def solve(data):
    if len(data) > 262144:
        # Large input: the stdlib JSON C scanner converts the integer
        # tokens (exact arbitrary precision, so weights up to 2**62 - 1
        # and totals past 2**63 stay exact) far faster than
        # map(int, data.split()). Imported lazily so small tests do not
        # pay the import. The trailing "0" absorbs the final separator
        # turned comma; the slices below stop at 2 + 3*m, ignoring it.
        from json import loads

        a = loads(b"[" + data.translate(_TABLE) + b"0]")
    else:
        a = list(map(int, data.split()))
    if not a:
        return 0
    n = a[0]
    if n <= 1:
        return 0
    m = a[1]
    if m < n - 1:
        return -1
    end = 2 + 3 * m
    # Pack each edge into one int: weight in high bits (w < 2**62),
    # endpoints below (n <= 50000 < 2**16). Sorting packed ints sorts
    # by weight exactly, with no tuple comparisons and no float loss.
    # Self-loops can never join a tree, so drop them before sorting.
    edges = [
        (w << 32) | (u << 16) | v
        for u, v, w in zip(a[2:end:3], a[3:end:3], a[4:end:3])
        if u != v
    ]
    del a
    edges.sort()
    total = 0
    taken = 0
    need = n - 1
    if m > 6 * n:
        # Dense graph: most scanned edges are rejected, so component
        # labels (two list lookups per edge) beat union-find finds.
        # Small-to-large relabelling keeps total merge work O(n log n).
        lab = list(range(n))
        members = [[i] for i in range(n)]
        for e in edges:
            ru = lab[(e >> 16) & 65535]
            rv = lab[e & 65535]
            if ru != rv:
                if len(members[ru]) < len(members[rv]):
                    ru, rv = rv, ru
                small = members[rv]
                for x in small:
                    lab[x] = ru
                members[ru].extend(small)
                members[rv] = []
                total += e >> 32
                taken += 1
                if taken == need:
                    return total
        return -1
    parent = list(range(n))
    size = [1] * n
    for e in edges:
        u = (e >> 16) & 65535
        v = e & 65535
        # find(u) / find(v) inlined, with path halving; union by size.
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    argv = sys.argv
    if len(argv) > 2:
        with open(argv[1], "rb") as f:
            data = f.read()
        ans = solve(data)
        with open(argv[2], "w") as f:
            f.write(str(ans))
            f.write("\n")
        return
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    ans = solve(data)
    out = name[:-2] + "out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out, "w") as f:
        f.write(str(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
