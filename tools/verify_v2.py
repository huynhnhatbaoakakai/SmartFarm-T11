"""Reproduce the PDF and map claims using geometry and fixed moves only.

Run from Sprout with Python -B tools/verify_v2.py path/to/plan.pdf
PyMuPDF is optional and needed only when reading the supplied V2 PDF.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from world import DIRS, ROOT, World

DELTA = {"R": (1, 0), "L": (-1, 0), "U": (0, -1), "D": (0, 1)}


def check(test, message):
    if not test:
        raise ValueError(message)


def service(cells, legal):
    return {(x + i, y + j) for x, y in cells for i, j in DIRS if legal((x + i, y + j))}


def distance(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def verify_pdf(path):
    import fitz

    with fitz.open(path) as doc:
        p = doc[2]
        boxes = [
            d["rect"]
            for d in p.get_drawings()
            if abs(d["rect"].width - 28) < 0.1 and abs(d["rect"].height - 28) < 0.1
        ]
        xs = sorted({round(b.x0) for b in boxes})
        ys = sorted({round(b.y0) for b in boxes})
        check((len(xs), len(ys), len(boxes)) == (9, 6, 54), "Unexpected PDF layout")
        board = {}
        for b in boxes:
            xy = xs.index(round(b.x0)), ys.index(round(b.y0))
            board[xy] = p.get_textbox(b).strip()
        check(
            "3 bước" in doc[8].get_text() and "phần dưới của A" in doc[8].get_text(),
            "Unexpected T02 text",
        )
    start = next(k for k, v in board.items() if v == "T")
    a = {k for k, v in board.items() if v == "A"}
    targets = service(a, lambda q: board.get(q) == "")
    nearest = {q for q in targets if distance(start, q) == 4}
    print(
        "PDF", len(xs), len(ys), "T", start, "A", sorted(a), "service", sorted(targets)
    )
    check(
        start == (0, 5)
        and a == {(1, 1), (2, 1)}
        and min(distance(start, q) for q in targets) == 4,
        "PDF coordinates",
    )
    check(nearest == {(0, 1), (1, 2)}, "PDF goals")
    for moves in ["UUUU", "UUUR"]:
        x, y = start
        for move in moves:
            dx, dy = DELTA[move]
            x, y = x + dx, y + dy
            check(board[x, y] == "", "Blocked PDF move")
        check((x, y) in nearest, "Wrong target")
        print("T02 PDF", moves, (x, y), len(moves))


def replay(w, idx, start, moves, end, expected):
    w.reset()
    b = w.bots[idx]
    check(
        w.walkable(start) and all(o.pos != start for o in w.bots if o != b),
        "Invalid start",
    )
    b.pos = b.prev = start
    costs = []
    for key in moves:
        check(w.step(idx, DELTA[key]) is None, (moves, key, b.pos))
        w.tick(0.2)
        costs.append(w.cost[w.terrain[b.pos]])
    print(w.theme, start, moves, b.pos, b.steps, sum(costs))
    check((b.pos, b.steps, sum(costs)) == (end, len(moves), expected), moves)


def verify_maps():
    s, c, m = [
        World(ROOT / "maps" / f"{n}.json") for n in ("sprout", "farm_01", "maple")
    ]
    for w in s, c, m:
        fees = {w.cost[k] for k in w.terrain.values() if k in w.cost}
        print(w.theme, w.w, w.h, w.spawns, fees)
    check(
        (s.w, s.h, c.w, c.h) == (20, 12, 40, 24) and set(s.cost.values()) == {1},
        "dimensions/cost",
    )
    a = {q for q, k in s.terrain.items() if k == "cabbage"}
    cells = service(a, s.walkable)
    check(
        min(distance((2, 5), q) for q in cells) == 2
        and {q for q in cells if distance((2, 5), q) == 2} == {(3, 4), (4, 5)},
        "A service",
    )
    for steps, end in [("RU", (3, 4)), ("RR", (4, 5)), ("RRLL", (2, 5))]:
        replay(s, 0, (2, 5), steps, end, len(steps))
    replay(c, 0, (18, 15), "DDDD", (18, 19), 10)
    replay(c, 0, (18, 15), "RDDDDL", (18, 19), 6)
    print("Maple", [(q, m.terrain[q]) for q in [(22, 11), (23, 11), (23, 12)]])
    replay(m, 2, (27, 12), "LLLLL", (22, 12), 13)
    replay(m, 2, (27, 12), "ULLLLDL", (22, 12), 9)
    # T04/T10, T11, T09. Each string is a fixed, manually specified route.
    replay(s, 0, (2, 5), "RRLLUUUUDDDDDRR", (4, 6), 15)
    replay(s, 1, (17, 6), "UUUUULDD", (16, 3), 8)
    replay(s, 1, (17, 6), "UULUUUR", (17, 1), 7)
    replay(s, 1, (17, 6), "UUUUU", (17, 1), 5)
    replay(s, 1, (17, 6), "UULUUURLDD", (16, 3), 10)
    replay(s, 0, (2, 5), "RRLLUUUU", (2, 1), 8)
    replay(s, 0, (2, 5), "UR", (3, 4), 2)
    for steps, end, n in [
        ("R" * 11 + "L" * 9 + "DU", (4, 5), 22),
        ("R" * 11 + "L" * 9 + "D", (4, 6), 21),
        ("RRDU" + "R" * 9, (13, 5), 13),
    ]:
        replay(s, 0, (2, 5), steps, end, n)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        verify_pdf(sys.argv[1])
    verify_maps()
