"""The discharge on the overview page: the dielectric breakdown model (Niemeyer, Pietronero & Wiesmann, 1984).
The cloud and the channel sit at potential 0, the ground and a lightning rod at potential 1; at each step one
neighbouring cell joins the channel with probability proportional to phi**ETA. The rod stands at the column of
the boundary of A- (90 points), so the discharge is drawn to the boundary, as pressure on a rating is; the rod is taller than any column of
students and the space below its tip is closed, so the discharge ends on the rod and never on the students.
Output: JSON with the grid size, the rod column, and the segments in the order of growth; segments of the
channel that reached the rod are marked as the main channel.
Usage: python3 -I strike.py out.json"""
import json, sys
import numpy as np

GW, GH, ETA, ROD_X, ROD_H, SRC_X = 76, 46, 1.6, 52, 24, 26
rng = np.random.default_rng(23)
on = np.zeros((GH, GW), bool)
fixed1 = np.zeros((GH, GW), bool)
fixed1[GH - 1, ROD_X - 3:ROD_X + 4] = True   # a short grounded base; the rest of the floor is insulating
fixed1[GH - 1 - ROD_H:GH, ROD_X] = True
on[0, SRC_X] = True
parent = {(0, SRC_X): None}
order = []
phi = np.tile(np.linspace(0, 1, GH)[:, None], (1, GW))
N8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]

def relax(phi, it):
    for _ in range(it):
        p = np.pad(phi, 1, mode="edge")
        phi = 0.25 * (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:])
        phi[on] = 0.0; phi[fixed1] = 1.0
    return phi

phi = relax(phi, 400)
hit = None
for step in range(4000):
    phi = relax(phi, 30)
    nb = np.zeros_like(on)
    for dy, dx in N8:
        nb[max(dy, 0):GH + min(dy, 0), max(dx, 0):GW + min(dx, 0)] |= on[max(-dy, 0):GH + min(-dy, 0), max(-dx, 0):GW + min(-dx, 0)]
    cand = nb & ~on & ~fixed1
    cand[GH - 1 - ROD_H + 1:, :] = False   # below the tip of the rod lie the students: the discharge does not go there
    ys, xs = np.nonzero(cand)
    w = np.clip(phi[ys, xs], 0, None) ** ETA
    k = rng.choice(len(ys), p=w / w.sum())
    y, x = ys[k], xs[k]
    adj = [(y + dy, x + dx) for dy, dx in N8 if 0 <= y + dy < GH and 0 <= x + dx < GW and on[y + dy, x + dx]]
    p = adj[rng.integers(len(adj))]
    on[y, x] = True; parent[(y, x)] = p; order.append(((int(x), int(y)), (int(p[1]), int(p[0]))))
    touch = [(y + dy, x + dx) for dy, dx in N8 if 0 <= y + dy < GH and 0 <= x + dx < GW and fixed1[y + dy, x + dx]]
    if touch:
        hit = (y, x); break
main = set()
c = hit
while c is not None and parent[c] is not None:
    main.add(((int(c[1]), int(c[0])), (int(parent[c][1]), int(parent[c][0])))); c = parent[c]
# sub-cell jitter of every node, so the channel does not read as a lattice
jit = {}
def J(p):
    if p not in jit:
        jit[p] = (round(p[0] + rng.uniform(-.42, .42), 2), round(p[1] + rng.uniform(-.42, .42), 2))
    return jit[p]
J((SRC_X, 0))
seg = [[*J(a), *J(b), int((a, b) in main)] for a, b in order]
json.dump(dict(w=GW, h=GH, rod_x=ROD_X, rod_h=ROD_H, hit=list(J((int(hit[1]), int(hit[0])))) if hit else None, seg=seg), open(sys.argv[1], "w"))
print("steps", len(order), "hit", hit, "main", len(main))
