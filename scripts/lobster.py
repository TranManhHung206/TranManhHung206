"""The lobster, posed three ways: exploring(), portrait() and departing().

Each body part is a simple solid shaded onto a pixel grid, outlined, then
stacked. Every pose places its own parts, so nothing is mirrored or shared
between views except the way a claw, an eye or a headphone cup is drawn.

Moving parts are drawn once per animation frame and swapped, which keeps every
pixel on the grid. The middle frame is the resting pose, and it is the only one
shown when animation is off.
"""

from math import atan2, cos, hypot, radians, sin

OUT = "#431826"
SHELL = ("#8f3030", "#cf5236", "#ff955f", "#ffc08f")   # dark to light
SHADE = ("#5f2230", "#93352f", "#c9583c", "#e27a50")   # far-side limbs
GEAR = ("#0b1c2b", "#28536a", "#3f6b80", "#9cc3cf")
CYAN, WHITE, EYE = "#56dee1", "#e8f7fa", "#071321"
LIGHT = (.35, -.94)                                    # light falls from the surface


class Part(dict):
    """Pixels of one body part: {(column, row): colour}."""

    def _tone(self, ramp, nx, ny):
        d = nx * LIGHT[0] + ny * LIGHT[1]
        return ramp[3 if d > .62 else 2 if d > -.18 else 1 if d > -.66 else 0]

    def blob(self, cx, cy, rx, ry, turn=0, ramp=SHELL):
        c, s, m = cos(radians(turn)), sin(radians(turn)), int(max(rx, ry)) + 2
        for j in range(int(cy) - m, int(cy) + m + 1):
            for i in range(int(cx) - m, int(cx) + m + 1):
                dx, dy = i - cx, j - cy
                a, b = (dx * c + dy * s) / rx, (dy * c - dx * s) / ry
                if a * a + b * b <= 1:
                    self[i, j] = self._tone(ramp, a * c - b * s, a * s + b * c)
        return self

    def limb(self, pts, ramp=SHELL):
        """A tapering tube through (x, y, radius) points."""
        for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
            steps = int(hypot(x1 - x0, y1 - y0) * 2) + 1
            for k in range(steps + 1):
                t = k / steps
                x, y, r = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t
                m = int(r) + 1
                for j in range(int(y) - m, int(y) + m + 2):
                    for i in range(int(x) - m, int(x) + m + 2):
                        dx, dy = i - x, j - y
                        if hypot(dx, dy) <= max(r, .55):
                            self[i, j] = self._tone(ramp, dx / max(r, 1), dy / max(r, 1))
        return self

    def line(self, pts, colour):
        """A one-pixel curve through control points (Catmull-Rom)."""
        p = [pts[0], *pts, pts[-1]]
        for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
            steps = int(hypot(c[0] - b[0], c[1] - b[1]) * 2) + 1
            for k in range(steps + 1):
                t = k / steps
                x, y = (.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t
                              + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1))
                self[round(x), round(y)] = colour
        return self

    def dots(self, colour, *cells):
        for cell in cells:
            self[cell] = colour
        return self

    def outlined(self, colour=OUT):
        edge = {(i + a, j + b) for i, j in self for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(self)
        self.update(dict.fromkeys(edge, colour))
        return self


def stack(*parts):
    out = Part()
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------- shared anatomy
def claw(x, y, angle, size=1.0, gape=20, ramp=SHELL):
    """Pincer hinged at (x, y) pointing along angle: a heavy palm, a fixed finger and a thumb."""
    def at(d, side, turn=0):
        a = radians(angle + turn)
        return x + (d * cos(a) - side * sin(a)) * size, y + (d * sin(a) + side * cos(a)) * size
    palm = Part().blob(*at(6, 0), 6.6 * size, 4.6 * size, angle, ramp)
    finger = Part().limb([(*at(9, 1.8), 2.9 * size), (*at(14, 3.0), 2.1 * size), (*at(18.5, 1.2), .6)], ramp)
    thumb = Part().limb([(*at(8, -2.6), 2.2 * size), (*at(12.5, -3.4, -gape * .5), 1.7 * size), (*at(17, -1.2, -gape), .6)], ramp)
    return stack(thumb.outlined(), stack(finger, palm).outlined())


def cup(x, y, rx, ry, turn=0):
    """A headphone cup seen partly from the side, with its lit speaker ring."""
    pad = Part().blob(x, y, rx, ry, turn, GEAR).outlined(GEAR[0])
    glow = Part().blob(x, y, rx * .55, ry * .55, turn, (CYAN,) * 4)
    return pad, glow


def band(pts, r=1.3):
    return Part().limb([(x, y, r) for x, y in pts], GEAR).outlined(GEAR[0])


def eye(x, y, bx, by, r=2.3):
    """An eye on a short stalk that starts at (bx, by)."""
    stalk = Part().limb([(bx, by, 1), (x, y, 1)]).outlined()
    ball = Part().blob(x, y, r, r, 0, (EYE,) * 4)
    return stack(stalk, ball.outlined(), Part().dots(WHITE, (round(x), round(y) - 1), (round(x) + 1, round(y) - 1)))


def legs(specs, ramp=SHELL):
    """Walking legs as (hip, knee, foot) triples."""
    return stack(*(Part().limb([(*h, 1.3), (*k, 1.1), (*f, .55)], ramp).outlined() for h, k, f in specs))


def fan(x, y, angle, size=1.0, spread=26):
    """Tail fan: a central telson with two uropods on each side."""
    out = Part()
    for off, length in ((2, 7.5), (-2, 7.5), (1, 9), (-1, 9), (0, 9.5)):
        a = radians(angle + off * spread)
        cx, cy = x + cos(a) * length * .62 * size, y + sin(a) * length * .62 * size
        lobe = Part().blob(cx, cy, length * .6 * size, 2.9 * size, angle + off * spread).outlined()
        rib = Part().line([(x + cos(a) * 3 * size, y + sin(a) * 3 * size), (x + cos(a) * length * .95 * size, y + sin(a) * length * .95 * size)], SHELL[1])
        out.update(lobe)
        out.update(rib)
    return out


def antenna(*pts):
    return Part().line(pts, SHELL[1])


# ------------------------------------------------------------------ poses
def exploring():
    """Three-quarter view, swimming right and up: one claw reaches out, the other hangs back."""
    def tail(k):
        spine = [(33, 37, 8.2), (28.5, 40.5, 7.8), (24, 43.6, 7.2), (19.6, 46 + k * .4, 6.5), (15.6, 47.4 + k * .9, 5.7), (12, 47.8 + k * 1.6, 4.9)]
        out = fan(9.5, 47.6 + k * 2, 174 - k * 8, 1.25, 29)
        for i, (x, y, r) in reversed(list(enumerate(spine))):
            turn = -36 + i * 9 - k * i
            out.update(Part().blob(x, y, r * .62, r, turn).outlined())
            out.update(Part().limb([(x + 1, y + r * .8, 1.2), (x - 2, y + r + 2.4, .7)], SHADE))  # swimmeret
        return out

    body = Part().blob(45, 29, 14.5, 9.2, -32)
    body.limb([(55, 21, 4.2), (60, 17, 2.2), (64.5, 13.5, .6)])       # rostrum
    groove = Part().line([(47.5, 21.5), (44, 27), (44.5, 34.5)], SHELL[1])
    spots = Part().dots(SHELL[3], (37, 28), (39, 26), (35, 31), (41, 31))
    cheek = Part().limb([(56, 27, 2), (60, 25, 1.4), (61.5, 27.5, .7)]).outlined()
    pad, glow = cup(46.5, 27, 4.8, 5.8, -20)

    def reach(k):   # far claw, stretched toward the signal
        arm = Part().limb([(56, 28, 2), (68, 29 - k * .5, 2.1), (75, 21 - k, 2.3)], SHADE).outlined()
        return stack(arm, claw(75, 20 - k, -48 + k * 5, .86, 26 + 8 * k, SHADE))

    def rest(k):    # near claw, larger, held low
        arm = Part().limb([(50, 36, 2.4), (57, 43 + k * .5, 2.5), (64, 41 + k, 2.7)]).outlined()
        return stack(arm, claw(64, 41 + k, 14 + k * 5, 1.12, 24 - 7 * k))

    def feelers(k):
        return stack(antenna((61, 16), (66, 6 - k), (60, -5 - k), (46, -9 + k), (30, -5 + 2 * k)),
                     antenna((62, 16), (72, 8 + k), (83, 5 + 2 * k), (93, 8 + 3 * k)))
    far_legs = legs([((44, 38), (50, 47), (45, 53)), ((40, 39), (43, 49), (37, 54))], SHADE)
    near_legs = legs([((46, 38), (47, 48), (40, 52)), ((41, 39), (39, 48), (31, 52)), ((37, 39), (32, 46), (25, 51))])
    return [("feel", [feelers(k) for k in (-1, 0, 1)]), ("reach", [reach(k) for k in (-1, 0, 1)]),
            ("still", [far_legs]), ("tail", [tail(k) for k in (-1, 0, 1)]),
            ("still", [stack(near_legs, eye(57.5, 12.5, 56, 18), band([(46, 11.5), (50, 11), (53, 14), (54, 20)]),
                             stack(body, groove, spots).outlined(), cheek, eye(57, 21.5, 53, 23),
                             band([(45.5, 22), (43, 16), (43.5, 12.8), (47, 11)]), pad)]),
            ("pulse", [glow]), ("rest", [rest(k) for k in (-1, 0, 1)])]


def portrait():
    """Head and headphones, turned three-quarters, with one claw raised into frame."""
    chest = Part().blob(13, 39, 11, 7, -20, SHADE).outlined()
    head = Part().blob(20, 27, 15, 12.5, -10)
    head.limb([(29, 22, 4), (33, 17.5, 2.2), (35.5, 13.5, .6)])
    groove = Part().line([(10, 19), (8.5, 27), (13, 36)], SHELL[1])
    freckles = Part().dots(SHELL[3], (23, 30), (26, 32), (21, 33))
    mouth = stack(Part().limb([(32, 32, 2), (37, 32, 1.5), (37.5, 36.5, .7)], SHADE).outlined(),
                  Part().limb([(27, 36, 2.2), (32.5, 37, 1.6), (33, 41.5, .7)]).outlined())
    pad, glow = cup(14, 26, 6, 7.4, -8)

    def feelers(k):
        return stack(antenna((33, 17), (37, 5 - k), (30, -5 - k), (17, -7 + k), (6, -3 + 2 * k)), antenna((35, 18), (44, 9 + k), (55, 8 + 2 * k)))

    def wave(k):
        return stack(Part().limb([(24, 42, 2.6), (36, 45, 2.7), (43, 40, 2.6)]).outlined(), claw(43, 39, -66 + 6 * k, 1.05, 26 + 6 * k))
    return [("feel", [feelers(k) for k in (-1, 0, 1)]),
            ("still", [stack(chest, eye(38.5, 20, 33, 24, 2.9), band([(18, 7.5), (25, 8), (30, 13), (31, 20)], 1.5), mouth,
                             stack(head, groove, freckles).outlined(), eye(28, 19.5, 26, 24, 3.1),
                             band([(13.5, 19), (11.5, 13), (13, 9), (18, 7.5)], 1.5), pad)]),
            ("pulse", [glow]), ("rest", [wave(k) for k in (-1, 0, 1)])]


def departing():
    """Seen from behind and above, swimming away up and to the right. The tail fan is nearest to us."""
    def tail(k):
        out = fan(12 - k * .8, 56.5, 118 + k * 7, 1.45, 29)
        spine = [(13, 55, 7.4), (14.6, 50, 7.9), (17, 45, 8.3), (20, 40.2, 8.6), (23.2, 35.8, 8.8)]
        for i, (x, y, r) in enumerate(spine):
            sway = -k * (4 - i) * .22
            out.update(Part().blob(x + sway, y, r, 4.4, 28 - i * 1.5).outlined())
            out.update(Part().dots(SHELL[3], (round(x + sway), round(y) - 2), (round(x + sway) + 1, round(y) - 2)))
        return out

    shell = Part().blob(29, 25.5, 9.4, 13, 32)
    ridge = Part().line([(24.5, 34), (29, 26), (33, 18)], SHELL[1])
    neck = Part().line([(21.5, 22), (28, 25.5), (36, 30)], SHELL[1])
    left_pad, left_glow = cup(24.5, 15, 3, 4.4, 32)
    right_pad, right_glow = cup(41, 25, 3, 4.4, 32)
    strap = band([(25, 13), (29, 9.5), (35, 11), (40, 16), (41.5, 22)], 1.4)

    def left(k):    # stretched ahead, toward the light
        arm = Part().limb([(27, 15, 2), (22, 7 - k * .5, 2), (25, 0 - k, 2.2)], SHADE).outlined()
        return stack(arm, claw(25, 0 - k, -66 + k * 5, .9, 22 + 6 * k, SHADE))

    def right(k):   # bent, trailing to the side
        arm = Part().limb([(38, 23, 2.2), (48, 25 + k * .5, 2.2), (53, 19 + k, 2.4)]).outlined()
        return stack(arm, claw(53, 19 + k, -38 - k * 5, 1.08, 24 - 6 * k))

    def feelers(k):
        return stack(antenna((33, 11), (30, -4), (16, -10 - k), (3, -4 + 2 * k), (-4, 8 + 3 * k)),
                     antenna((37, 13), (46, 0), (60, -4 + k), (72, 3 + 3 * k)))
    side_legs = legs([((23, 24), (13, 20), (7, 25)), ((21, 28), (10, 27), (4, 33)), ((20, 32), (10, 34), (5, 41)),
                      ((36, 31), (43, 35), (41, 43)), ((34, 34), (39, 41), (35, 48)), ((31, 36), (34, 44), (29, 51))], SHADE)
    return [("feel", [feelers(k) for k in (-1, 0, 1)]), ("reach", [left(k) for k in (-1, 0, 1)]), ("rest", [right(k) for k in (-1, 0, 1)]),
            ("still", [side_legs]), ("tail", [tail(k) for k in (-1, 0, 1)]),
            ("still", [stack(stack(shell, ridge, neck).outlined(), left_pad, right_pad, strap)]),
            ("pulse", [stack(left_glow, right_glow)])]


# ----------------------------------------------------------------- output
CSS = """
.fa,.fb,.fc{animation-timing-function:step-end;animation-iteration-count:infinite}
.fa{animation-name:fa}.fb{animation-name:fb}.fc{animation-name:fc}
.feel>*{animation-duration:3.6s}.reach>*{animation-duration:5.2s}.rest>*{animation-duration:6.8s}.tail>*{animation-duration:2.8s}
@keyframes fa{0%{opacity:1}25%,100%{opacity:0}}
@keyframes fb{0%{opacity:0}25%{opacity:1}50%{opacity:0}75%,100%{opacity:1}}
@keyframes fc{0%{opacity:0}50%{opacity:1}75%,100%{opacity:0}}
"""


def _path(part, x, y, u):
    runs = {}
    for i, j in sorted(part, key=lambda c: (c[1], c[0])):
        rows = runs.setdefault(part[i, j], [])
        if rows and rows[-1][1] == j and rows[-1][0] + rows[-1][2] == i:
            rows[-1][2] += 1
        else:
            rows.append([i, j, 1])
    return "".join('<path fill="%s" d="%s"/>' % (c, "".join(f"M{x + i * u:g} {y + j * u:g}h{w * u:g}v{u:g}h{-w * u:g}z" for i, j, w in r))
                   for c, r in runs.items())


def draw(pose, x, y, u):
    """SVG for a pose with grid origin at (x, y) and u units per pixel."""
    out = []
    for name, frames in pose:
        if len(frames) == 1:
            out.append(f'<g class="{name}">{_path(frames[0], x, y, u)}</g>')
        else:
            out.append(f'<g class="{name}">' + "".join(
                f'<g class="f{f}" opacity="{int(f == "b")}">{_path(p, x, y, u)}</g>' for f, p in zip("abc", frames)) + "</g>")
    return f'<g shape-rendering="crispEdges">{"".join(out)}</g>'
