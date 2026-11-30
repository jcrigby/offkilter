"""The tile pantograph's linkage: where every axis is for a place of the
follower, and what is near what, seen from above. Pure Python, no
kernel: build.py draws what this lays out, and the test works the
same sums again.

A reducing pantograph is two arms and a parallelogram. With the fixed
pivot O at the origin, arm 1 runs from O to the elbow A, and arm 2 from
A out to the follower. B is on arm 1, a third of the way from O to A;
C is on arm 2, a third of the way from A toward the follower's end. The
router link is pinned at B and the fourth link at C, and they meet at
P. Then B, P, C, A is a parallelogram, the router link is always
parallel to arm 2, and P is always a third of the way from O to the
point F at arm 2's end.

A pin cannot go through a router. So the router is clamped on the
router link `d` past P, and the follower is put three times as far
past F on arm 2, in the same direction: the two links are parallel, so
the bit is still a third of the way from O to the follower, exactly.
"""
import math

RATIO = 1.0 / 3.0


def left(u):
    return (-u[1], u[0])


def add(p, u, a=0.0, n=0.0):
    """A point `a` along u and `n` to its left from p."""
    m = left(u)
    return (p[0] + u[0] * a + m[0] * n, p[1] + u[1] * a + m[1] * n)


def pose(arm, d, follower):
    """The linkage with the follower at a place: every axis, and the two directions. `d` is the router's offset
    past P as (along the router link, to its left). The elbow is taken on the left of the line from the pivot to
    the follower. None if the follower is out of reach."""
    # the follower is 3 d past F in arm 2's own frame; F is `arm` from A along arm 2
    fa, fn = arm + d[0] / RATIO, d[1] / RATIO          # the follower in arm 2's frame, from A
    reach = math.hypot(fa, fn)
    dist = math.hypot(*follower)
    if not abs(arm - reach) < dist < arm + reach:
        return None
    c = (arm * arm + dist * dist - reach * reach) / (2 * arm * dist)
    th = math.atan2(follower[1], follower[0]) + math.acos(max(-1.0, min(1.0, c)))
    a_ = (arm * math.cos(th), arm * math.sin(th))
    # arm 2's direction: the follower is at A + fa u2 + fn left(u2)
    w = (follower[0] - a_[0], follower[1] - a_[1])
    u2 = ((w[0] * fa + w[1] * fn) / (reach * reach), (w[1] * fa - w[0] * fn) / (reach * reach))
    u1 = (a_[0] / arm, a_[1] / arm)
    b_ = (a_[0] * RATIO, a_[1] * RATIO)
    c_ = add(a_, u2, arm * RATIO)
    p_ = add(b_, u2, arm * RATIO)
    return {"O": (0.0, 0.0), "A": a_, "B": b_, "C": c_, "P": p_, "bit": add(p_, u2, d[0], d[1]), "follower": add(a_, u2, fa, fn), "u1": u1, "u2": u2,
            "elbow": math.degrees(math.acos(max(-1.0, min(1.0, -(u1[0] * u2[0] + u1[1] * u2[1])))))}


def box(p, u, along, normal):
    """A rectangle in plan: from p, `along` (a pair) along u and `normal` (a pair) to its left."""
    return [add(p, u, along[0], normal[0]), add(p, u, along[1], normal[0]), add(p, u, along[1], normal[1]), add(p, u, along[0], normal[1])]


def ring(c, r, n=24):
    return [(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _inside(q, poly):
    sign = None
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        s = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
        if abs(s) < 1e-12:
            continue
        if sign is None:
            sign = s > 0
        elif (s > 0) != sign:
            return False
    return True


def apart(p, q):
    """How far apart two convex shapes are; less than nothing if they meet (by how far a corner of one is inside the other)."""
    gap = min(min(_seg(v, q[i - 1], q[i]) for v in p for i in range(len(q))), min(_seg(v, p[i - 1], p[i]) for v in q for i in range(len(p))))
    if any(_inside(v, q) for v in p) or any(_inside(v, p) for v in q):
        return -gap
    # two rectangles can cross with no corner of either in the other
    for i in range(len(p)):
        for j in range(len(q)):
            a, b, c, e = p[i - 1], p[i], q[j - 1], q[j]
            d1 = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            d2 = (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])
            d3 = (e[0] - c[0]) * (a[1] - c[1]) - (e[1] - c[1]) * (a[0] - c[0])
            d4 = (e[0] - c[0]) * (b[1] - c[1]) - (e[1] - c[1]) * (b[0] - c[0])
            if d1 * d2 < 0 and d3 * d4 < 0:
                return -0.0001
    return gap
