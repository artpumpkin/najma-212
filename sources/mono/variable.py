"""Point-for-point fitting for the variable font: no boolean operations, so every master keeps the same points."""
import math, unicodedata
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.geometry.polygon import orient
import build_mono as m

def offset(cs, gx, gy, keep=lambda x: False):
    """grow (or thin, if negative) strokes by moving each point; ink is on the right of every contour"""
    out = []
    for c in cs:
        pts, n = [], len(c)
        for i, p in enumerate(c):
            normals = []
            for step in (-1, 1):                          # nearest distinct neighbour on each side
                for k in range(1, n):
                    q = c[(i + step * k) % n]
                    if math.dist(p, q) > .5: break
                ex, ey = (p[0] - q[0], p[1] - q[1]) if step < 0 else (q[0] - p[0], q[1] - p[1])
                l = math.hypot(ex, ey) or 1
                nx, ny = -ey / l, ex / l
                normals.append((nx, ny, gx * nx * nx + gy * ny * ny))
            if gy == 0:
                # horizontal-only offset must not slide angled tops/bottoms vertically into accents;
                # on a symmetric pointed tip, average opposite normals so tips stay centered
                vy = 0.0
                n0x, n1x = normals[0][0], normals[1][0]
                if n0x * n1x < 0 and abs(abs(n0x) - abs(n1x)) < 0.15:
                    vx = gx * (n0x + n1x) / 2
                else:
                    vx = gx * max((n0x, n1x), key=abs)
            else:
                (a, b, e), (d, f, g) = normals
                det = a * f - b * d
                if abs(det) > .2: vx, vy = (e * f - b * g) / det, (a * g - e * d) / det
                else: vx, vy = (a * e + d * g) / 2, (b * e + f * g) / 2
            lim = 2.5 * max(abs(gx), abs(gy))
            l = math.hypot(vx, vy)
            if l > lim: vx, vy = vx * lim / l, vy * lim / l
            pts.append((p[0] + (0 if keep(p[0]) else vx), p[1] + vy))
        # prevent narrow horizontal edges or V-notches from flipping past each other and creating bowties;
        # keep a 2-unit gap in the original direction so ufo2ft never drops a zero-length segment
        for i in range(n):
            j = (i + 1) % n
            if abs(c[i][1] - c[j][1]) < 6:
                odx = c[j][0] - c[i][0]
                ndx = pts[j][0] - pts[i][0]
                if odx != 0 and odx * ndx < 0:
                    mx = (pts[i][0] + pts[j][0]) / 2
                    sgn = 1.0 if odx > 0 else -1.0
                    pts[i] = (mx - sgn, pts[i][1])
                    pts[j] = (mx + sgn, pts[j][1])
            k = (i + 2) % n
            if n in (7, 8, 14) and abs(c[i][1] - c[k][1]) < 6:
                odx = c[k][0] - c[i][0]
                ndx = pts[k][0] - pts[i][0]
                if odx != 0 and odx * ndx < 0:
                    mx = (pts[i][0] + pts[k][0]) / 2
                    sgn = 1.0 if odx > 0 else -1.0
                    pts[i] = (mx - sgn, pts[i][1])
                    pts[k] = (mx + sgn, pts[k][1])
        out.append(pts)
    return out

def inset_cs(cs, d):
    """thin contours inward by d, capping erosion on small upper diacritics and thin strokes so contours never invert"""
    if d <= 0: return cs
    out = []
    for c in cs:
        a, b, e, f = bounds([c])
        p = Polygon(c).buffer(0)
        stroke = (2 * p.area / p.length) if p.length else 0
        if max(e - a, f - b) < 350 and b > 700:
            dp = min(d, 8.0)
        elif stroke > 0 and stroke < 95:
            dp = min(d, max(0.0, (stroke - 42.0) / 2.0))
        else:
            dp = d
        out += offset([c], -dp, -dp)
    return out

def move(cs, sx=1, dx=0, sy=1, dy=0):
    return [[(x * sx + dx, y * sy + dy) for x, y in c] for c in cs]

def bounds(cs):
    xs, ys = [x for c in cs for x, _ in c], [y for c in cs for _, y in c]
    return min(xs), min(ys), max(xs), max(ys)

def rings(g):
    """shapely shape -> contours in the same direction as the source font"""
    out = []
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        p = orient(p, sign=-1.0)
        out += [list(r.coords)[:-1] for r in [p.exterior, *p.interiors]]
    return out

def arabic(cs, n, adv, d):
    left, right = m.joins(n)
    keep = lambda x: (left and x <= -8) or (right and x >= adv + 8)
    return move(offset(cs, -d, -d, keep), dy=-d)

def smooth_horn_cs(cs):
    """remove the 2-step staircase on the 6-point horn contour by placing the two inner notch points on the diagonal"""
    out = []
    for c in cs:
        if len(c) == 6:
            # Find the longest top-to-bottom outer bottom edge, then straighten the opposite 2-point stair
            ys = [p[1] for p in c]
            y_min, y_max = min(ys), max(ys)
            if y_max - y_min > 120:
                idx_max = ys.index(y_max)
                # Walk both sides from idx_max to find the corner at ~y_min+100 (where the stem meets the horn)
                p_tip = c[idx_max]
                p_prev = c[(idx_max - 2) % 6]
                p_next = c[(idx_max + 2) % 6]
                # The stair side is the one with the intermediate corner strictly below y_max and above y_min + 60
                for step in (-1, 1):
                    i1 = (idx_max + step) % 6
                    i2 = (idx_max + 2 * step) % 6
                    i3 = (idx_max + 3 * step) % 6
                    if y_min + 40 < c[i1][1] < y_max - 15 and y_min + 40 < c[i2][1] < y_max - 15 and c[i2][1] <= c[i1][1] + 5:
                        p_a, p_b = c[i3], p_tip
                        c = list(c)
                        c[i1] = (p_b[0] + (p_a[0] - p_b[0]) * 0.33, p_b[1] + (p_a[1] - p_b[1]) * 0.33)
                        c[i2] = (p_b[0] + (p_a[0] - p_b[0]) * 0.67, p_b[1] + (p_a[1] - p_b[1]) * 0.67)
                        break
        out.append(c)
    return out

def latin(cs, n, ch, d_in, stem, master, zero_width):
    if ch == '@':
        a, b, c, e = bounds(cs)
        want_w = m.CELL - 60
        sx = want_w / (c - a)
        sy = min(1.0, sx * 1.25)
        mx, my = (a + c) / 2, (b + e) / 2
        cs = move(cs, sx=sx, dx=mx * (1 - sx), sy=sy, dy=my * (1 - sy))
        delta = max(-22.0, min(26.0, (stem * .78 - colour(cs)) / 2))
        if abs(delta) > 1:
            cs = offset(cs, delta, delta)
        a, b, c, e = bounds(cs)
        if c - a > want_w:
            s2 = want_w / (c - a)
            mx = (a + c) / 2
            cs = move(cs, sx=s2, dx=mx * (1 - s2))
            sx *= s2
            a, b, c, e = bounds(cs)
        shift = (-m.CELL / 2 if zero_width else m.CELL / 2) - (a + c) / 2
        cs = move(cs, dx=shift, dy=485 - (b + e) / 2)
        return cs, sx, shift
    base = unicodedata.normalize('NFD', ch)[0] if ch else ''
    crowded = base in m.CROWDED
    tight = base in m.TIGHT_CROWDED
    x0, y0, x1, y1 = bounds(cs)
    if y1 - y0 > 500 and (not ch or (ch not in tuple(m.PUNCT) and ch not in '\u2074\u2077\u2264\u2265')):
        cs = inset_cs(cs, d_in)
        _, b, _, e = bounds(cs)
        if e - b > 250: cs = move(cs, sy=(y1 - y0) / (e - b), dy=y0 - b * (y1 - y0) / (e - b))
    extra = []
    root = {'\u0131': 'i', '\u0142': 'l', '\u0140': 'l'}.get(base, base)
    if root in ('I', 'l'):
        hits = [p[0] + (q[0] - p[0]) * (350 - p[1]) / (q[1] - p[1]) for c in cs for p, q in zip(c, c[1:] + c[:1]) if (p[1] - 350) * (q[1] - 350) < 0]
        if hits:
            hits.sort()
            pairs = list(zip(hits[::2], hits[1::2]))
            a, b = max(pairs, key=lambda p: p[1] - p[0]) if pairs else (hits[0], hits[1])
            mid, h = (a + b) / 2, stem * .72
            is_stem = lambda c: max(y for _, y in c) > 800 and min(y for _, y in c) < 350
            if root == 'I':
                cs = [[(x, (h / 2 if -150 < y < h / 2 else 1000 - h / 2 if 1000 - h / 2 < y <= 1010 else y) if a - 40 <= x <= b + 40 else y) for x, y in c] if is_stem(c) else c for c in cs]
                bars = [m.foot(mid - 330, mid + 330, 0, h), m.foot(mid - 330, mid + 330, 1000 - h, h)]
            else:
                cs = [[(x, h / 2 if -150 < y < h / 2 and a - 40 <= x <= b + 40 else y) for x, y in c] if is_stem(c) else c for c in cs]
                top = max(y for c in cs if is_stem(c) for x, y in c if a - 40 <= x <= b + 40 and y <= 1120)
                bars = [m.foot(mid - 310, mid + 330, 0, h), m.foot(a - 250, mid, top - h - 55, h)]
            extra = [r for g in bars for r in rings(g)]
    if ch in ('(', ')'): cs = rings(m.paren(box(*bounds(cs)), stem, ch == '('))
    if ch and ch in m.PUNCT:
        grown = []
        for c in cs:
            a, b, e, f = bounds([c])
            k = 1.18 if max(e - a, f - b) < master * 2.6 else 1
            grown.append([((x - (a + e) / 2) * k + (a + e) / 2, (y - b) * k + b) for x, y in c])
        cs = grown
    if ch == '\u2026':
        r = min(stem * .6, m.ROOM / 7.4)
        cs = [c for x in (-2.7 * r, 0, 2.7 * r) for c in rings(m.pentagon(x, r * .95, r))]
    if ch in ('|', '\u00a6'):
        a, b, _, f = bounds(cs); w = stem * 1.05; mid = (b + f) / 2
        parts = [box(a, b, a + w, f)] if ch == '|' else [box(a, b, a + w, mid - 90), box(a, mid + 90, a + w, f)]
        cs = [r for p in parts for r in rings(p)]
    cs += extra
    a, _, b, _ = bounds(cs)
    scale, want = 1, m.ROOM - 10
    if ch and unicodedata.category(base) == 'Ll' and base not in 'i\u0131j\u0142l' and 500 < b - a < want:
        scale = (want - stem) / (b - a - stem)
        cs = offset(move(cs, sx=scale), -stem * (scale - 1) / 2, 0)
        a, _, b, _ = bounds(cs)
    RING_CHARS = '\u00c5\u00e5\u016e\u016f\u1e98\u1e99'
    HORN_UPPER = '\u1ee8\u1eea\u1eec\u1eee\u1eda\u1edc\u1ede\u1ee0'
    HORN_LOWER = '\u1ee9\u1eeb\u1eed\u1eef\u1edb\u1edd\u1edf\u1ee1'
    if b - a > m.ROOM:
        own = stem * .8 if crowded else stem
        s = (m.ROOM - own) / (b - a - own)
        add = own * (1 - s) * (.9 if crowded else 1)
        if tight:
            cap = 48.0 if base == '\u2030' else 38.0 if base == '\u00c6' else 58.0
            add = min(add, cap)
        if ch and ch in RING_CHARS:
            y_cut = 1030 if ch in '\u00c5\u016e' else 740
            base_cs = [c for c in cs if bounds([c])[1] <= y_cut]
            if base_cs:
                cs = offset(move(base_cs, sx=s), add / 2, 0)
            else:
                cs = offset(move(cs, sx=s), add / 2, 0)
        else:
            cs = offset(move(cs, sx=s), add / 2, 0)
        a, _, b, _ = bounds(cs)
        scale *= s
    if ch and (ch in HORN_UPPER or ch in HORN_LOWER):
        is_up = ch in HORN_UPPER
        y_cut = 1030 if is_up else 740
        acc_cs = [c for c in cs if bounds([c])[1] > y_cut]
        rest_cs = [c for c in cs if bounds([c])[1] <= y_cut]
        base_cs = [c for c in rest_cs if bounds([c])[1] < 100]
        horn_cs = [c for c in rest_cs if bounds([c])[1] >= 500]
        if acc_cs and base_cs:
            ax0, ay0, ax1, ay1 = bounds(acc_cs)
            bx0, _, bx1, by1 = bounds(base_cs)
            min_gap = 74 if is_up else 64
            dy = max(0, (by1 + min_gap) - ay0)
            dx = (bx0 + bx1) / 2 - (ax0 + ax1) / 2
            if horn_cs:
                hx0, _, _, hy1 = bounds(horn_cs)
                if ay0 + dy < hy1 + 10 and (ax1 + dx) > (hx0 - 20):
                    dx -= (ax1 + dx) - (hx0 - 20)
            acc_cs = move(acc_cs, dx=dx, dy=dy)
            cs = rest_cs + acc_cs
            a, _, b, _ = bounds(cs)
    if base == 'j' and not zero_width:
        hits = [p[0] + (q[0] - p[0]) * (350 - p[1]) / (q[1] - p[1]) for c in cs for p, q in zip(c, c[1:] + c[:1]) if (p[1] - 350) * (q[1] - 350) < 0]
        if len(hits) >= 2:
            hits.sort()
            shift = m.CELL / 2 - (hits[0] + hits[1]) / 2
        else:
            shift = m.CELL / 2 - (a + b) / 2
    else:
        shift = (-m.CELL / 2 if zero_width else m.CELL / 2) - (a + b) / 2
    cs = move(cs, dx=shift)
    if ch == '0' and not n.startswith('zero.slash'):
        a, b, e, f = bounds(cs)
        cs += rings(m.pentagon((a + e) / 2, (b + f) / 2, max(62, stem * .62)))
    if ch == '\u2116':
        # raise the underline bar (-) and little circle (o) so № sits cleanly balanced
        raised = []
        for c in cs:
            a, b, e, f = bounds([c])
            if a > 350 and f < 320:
                raised.append([(x + 12, y + 95) for x, y in c])
            elif a > 350 and b > 350:
                raised.append([(x + 10, y + 85) for x, y in c])
            else:
                raised.append(c)
        cs = raised
    if ch and ch in '\u01af\u01b0\u1ee8\u1ee9\u1eea\u1eeb\u1eec\u1eed\u1eee\u1eef\u1ef0\u1ef1\u01a0\u01a1\u1eda\u1edb\u1edc\u1edd\u1ede\u1edf\u1ee0\u1ee1\u1ee2\u1ee3':
        cs = smooth_horn_cs(cs)
    return cs, scale, shift

def chevron(tip, back, yc, h, t):
    """the same arrow head as the static fonts, always six points"""
    dx = back - tip
    length = math.hypot(dx, h)
    nx, ny = -h / length, dx / length
    def end(s, up):                                        # where an edge of an arm meets the leaning cut
        u = (dx + up * m.C * s * ny * t / 2 - s * nx * t / 2) / (dx - up * m.C * h)
        return tip + s * nx * t / 2 + u * dx, yc + up * (s * ny * t / 2 + u * h)
    def apex(s):
        u = -s * ny * t / 2 / h
        return tip + s * nx * t / 2 + u * dx, yc
    return Polygon([end(1, 1), apex(1), end(1, -1), end(-1, -1), apex(-1), end(-1, 1)])

def colour(cs):
    return m.colour(m.shape(cs))

def even_out(cs, ref, ch=None):
    """the static fonts' stroke balancing, done point by point; height stays put"""
    d = max(-24.0, min(24.0, (ref - colour(cs)) / 2))
    if ch in m.TIGHT_CROWDED: d = min(d, 0.0)
    if abs(d) < 2: return cs
    _, y0, _, y1 = bounds(cs)
    out = inset_cs(cs, -d) if d < 0 else offset(cs, d, d)
    _, b, _, e = bounds(out)
    if e - b > 250: out = move(out, sy=(y1 - y0) / (e - b), dy=y0 - b * (y1 - y0) / (e - b))
    return out

def ligatures(stem):
    """the coding signs as overlapping pieces instead of one merged outline"""
    real, head = m.unary_union, m.chevron
    def keep(parts):
        flat = []
        for p in parts: flat += list(p.geoms) if hasattr(p, 'geoms') else [p]
        return MultiPolygon(flat)
    m.unary_union, m.chevron = keep, chevron
    try: return {n: rings(g) for n, g in m.shapes(stem, 2 * m.CELL).items()}
    finally: m.unary_union, m.chevron = real, head

def draw(glyph, cs):
    glyph.contours.clear(); glyph.components.clear()
    pen = glyph.getPen()
    for c in cs:
        c = [(round(x), round(y)) for x, y in c][::-1]     # UFO direction
        pen.moveTo(c[0]); [pen.lineTo(q) for q in c[1:]]; pen.closePath()
    glyph.lib['public.truetype.overlap'] = True
