"""router.py - orthogonal grid maze router for the integrated schematic.

Grid unit = 2.54 mm. Rules that keep KiCad connectivity exact:
  * a node is either free, used straight by one net (horizontal or vertical), crossed by two nets (one straight
    horizontal, the other straight vertical - KiCad does not join crossing wires), or 'full' (pin, pin stub, bend,
    branch, end) for exactly one net;
  * pins are leaves: a wire enters a pin only from its outward stub, nothing ever passes through a pin;
  * a net may branch only at its own non-crossed nodes (T junction, max degree 3);
  * blocked nodes (symbol bodies, pin lines, texts, frames titles) are never used; the isolation barrier blocks
    every horizontal edge that crosses it.
"""
import heapq

DX = (1, -1, 0, 0)
DY = (0, 0, 1, -1)
REV = (1, 0, 3, 2)
BEND, CROSS, NEAR, JUNC = 3.0, 12.0, 0.6, 1.0


class Grid:
    def __init__(self, W, H):
        self.W, self.H, N = W, H, W * H
        self.N = N
        self.blk = bytearray(N)
        self.full = [-1] * N
        self.oh = [-1] * N
        self.ov = [-1] * N
        self.pin = {}            # node -> (net, outward dir, label)
        self.stub = {}           # stub node -> its pin node
        self._startpins = set()
        self.barx = None         # barrier between x=barx and barx+1
        self.edges = {}          # net -> set of (a, b) a<b
        self.deg = {}            # net -> {node: degree}
        for x in range(W):
            self.blk[x] = self.blk[(H - 1) * W + x] = 1
        for y in range(H):
            self.blk[y * W] = self.blk[y * W + W - 1] = 1
        self.step = (1, -1, W, -W)

    # ------------------------------------------------------------------ helpers
    def c(self, x, y):
        return y * self.W + x

    def xy(self, c):
        return c % self.W, c // self.W

    def block_rect(self, x0, y0, x1, y1):
        for y in range(max(0, y0), min(self.H, y1 + 1)):
            for x in range(max(0, x0), min(self.W, x1 + 1)):
                c = y * self.W + x
                if c not in self.pin and c not in self.stub:
                    self.blk[c] = 1

    def make_near(self):
        W, N = self.W, self.N
        nr = bytearray(N)
        b = self.blk
        for c in range(W, N - W):
            if b[c - 1] or b[c + 1] or b[c - W] or b[c + W]:
                nr[c] = 1
        self.near = nr

    def crosses_barrier(self, c, e):
        if self.barx is None or e > 1:
            return False
        x = c % self.W
        return (e == 0 and x == self.barx) or (e == 1 and x == self.barx + 1)

    def snapshot(self):
        return (bytes(self.blk), list(self.full), list(self.oh), list(self.ov),
                {k: set(v) for k, v in self.edges.items()}, {k: dict(v) for k, v in self.deg.items()})

    def restore(self, s):
        self.blk = bytearray(s[0]); self.full = list(s[1]); self.oh = list(s[2]); self.ov = list(s[3])
        self.edges = {k: set(v) for k, v in s[4].items()}; self.deg = {k: dict(v) for k, v in s[5].items()}

    # ------------------------------------------------------------------ node state
    def other_occ(self, c, net):
        """True if another net uses node c in any way."""
        f = self.full[c]
        if f != -1 and f != net:
            return True
        h, v = self.oh[c], self.ov[c]
        return (h != -1 and h != net) or (v != -1 and v != net)

    def own(self, c, net):
        return c in self.deg.get(net, ())

    def branchable(self, c, net):
        if c in self.pin:
            return False
        if self.deg.get(net, {}).get(c, 0) >= 3:
            return False
        return not self.other_occ(c, net)

    def enter_cost(self, v, e, net, targets):
        """cost of stepping into v moving in direction e, or None if illegal. returns (cost, is_goal)."""
        if v in targets:
            return (1.0, True) if e == REV[targets[v]] else None
        if v in self.pin or self.blk[v]:
            return None
        sp = self.stub.get(v)
        if sp is not None and sp not in targets and sp not in self._startpins:
            return None
        f = self.full[v]
        if f != -1 and f != net:
            return None
        if v in self.deg.get(net, ()):
            return None
        if e < 2:
            if self.oh[v] != -1:
                return None
            cr = self.ov[v] != -1
        else:
            if self.ov[v] != -1:
                return None
            cr = self.oh[v] != -1
        if cr and f != -1:
            return None
        return (1.0 + (CROSS if cr else 0.0) + (NEAR if self.near[v] else 0.0), False)

    def can_bend(self, c, d, net):
        if c in self.pin:
            return True     # start pin (first move forced outward by caller)
        if d < 2:
            return self.ov[c] == -1 or self.ov[c] == net
        return self.oh[c] == -1 or self.oh[c] == net

    # ------------------------------------------------------------------ search
    def search(self, net, starts, targets, goal_fn=None, maxcost=None, hfun=None):
        """A* from start states [(node, dir_allowed or None, cost0)] to target pins {node: outward dir} or goal_fn.
        returns path node list (start .. goal) or None."""
        W = self.W
        if hfun is None and targets:
            tl = [self.xy(t) for t in targets]

            def hfun(c):
                x, y = c % W, c // W
                return min(abs(x - tx) + abs(y - ty) for tx, ty in tl)
        elif hfun is None:
            hfun = lambda c: 0
        openh, best, parent = [], {}, {}
        self._startpins = {u for (u, _, _) in starts if u in self.pin}
        cnt = 0
        for (u, dirs, c0) in starts:
            for e in dirs:
                if self.crosses_barrier(u, e):
                    continue
                v = u + self.step[e]
                r = self.enter_cost(v, e, net, targets)
                if r is None:
                    continue
                g = c0 + r[0]
                k = v * 4 + e
                if g < best.get(k, 1e18):
                    best[k] = g
                    parent[k] = -(u + 1)            # start marker
                    cnt += 1
                    heapq.heappush(openh, (g + hfun(v), cnt, g, v, e, r[1]))
        while openh:
            f, _, g, c, d, isgoal = heapq.heappop(openh)
            k = c * 4 + d
            if g > best.get(k, 1e18):
                continue
            if isgoal or (goal_fn is not None and goal_fn(c, d)):
                path, kk = [c], k
                while True:
                    p = parent[kk]
                    if p < 0:
                        path.append(-p - 1)
                        break
                    path.append(p // 4)
                    kk = p
                return path[::-1]
            if maxcost is not None and g > maxcost:
                continue
            for e in range(4):
                if e == REV[d]:
                    continue
                if self.crosses_barrier(c, e):
                    continue
                add = 0.0
                if e != d:
                    if not self.can_bend(c, d, net):
                        continue
                    add = BEND
                v = c + self.step[e]
                r = self.enter_cost(v, e, net, targets)
                if r is None:
                    continue
                ng = g + add + r[0]
                kv = v * 4 + e
                if ng < best.get(kv, 1e18):
                    best[kv] = ng
                    parent[kv] = k
                    cnt += 1
                    heapq.heappush(openh, (ng + hfun(v), cnt, ng, v, e, r[1]))
        return None

    # ------------------------------------------------------------------ commit
    def commit(self, net, path):
        E = self.edges.setdefault(net, set())
        D = self.deg.setdefault(net, {})
        for a, b in zip(path, path[1:]):
            key = (a, b) if a < b else (b, a)
            if key in E:
                continue
            E.add(key)
            D[a] = D.get(a, 0) + 1
            D[b] = D.get(b, 0) + 1
        W = self.W
        for c in path:
            if c in self.pin:
                continue
            dirs = set()
            for (a, b) in ((c, c + 1), (c - 1, c), (c, c + W), (c - W, c)):
                if (a, b) in E:
                    dirs.add("h" if b - a == 1 else "v")
            if D.get(c, 0) == 2 and dirs == {"h"}:
                self.oh[c] = net
            elif D.get(c, 0) == 2 and dirs == {"v"}:
                self.ov[c] = net
            else:
                self.full[c] = net
