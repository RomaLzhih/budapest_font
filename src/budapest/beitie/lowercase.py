"""Beitie upright lowercase a-z, and the single-storey g (g.ss03)."""

from __future__ import annotations

import math

from budapest.beitie.kit import ABOVE, BELOW, LEFT, RIGHT, SIDE, Bar, Proportions, beak, ctrl_for, meet, shape, wedge
from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def dotless_i(s: StyleConfig) -> GlyphCanvas:
    """The upright i without its lozenge, where the i stands (the accented i's are built on it)."""
    p = Proportions(s)
    g = GlyphCanvas(p.W)
    ix = p.cx + 10
    g.rect(ix - p.hv, 0, ix + p.hv, p.xh)
    wedge(g, ix - p.hv, ix - p.hv + 2.0, p.xh, 144, 0.0, p.bt, p.bt2, d=-1)   # blade flag
    wedge(g, ix - p.hv, ix + p.hv, 0, 152, 144, p.bt, p.bt2, d=1)             # blade foot
    g.center_x_in_cell()
    return g


def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Proportions(s)
    stroke, arc = p.stroke, p.arc  # kit.stroke / kit.arc with this style's flare
    v, h, hv = p.v, p.h, p.hv
    xh, asc, desc, ov, cx, W = p.xh, p.asc, p.desc, p.ov, p.cx, p.W
    SL, SR, OL, OR = p.SL, p.SR, p.OL, p.OR
    e, H, T = p.e, p.H, p.T
    hb = p.hb
    bold = s.is_bold
    G: dict[str, GlyphCanvas] = {}
    JT = 0.58          # how thin a curve gets where it branches from / runs into a stem

    def flag(g, xl, top, reach=None):
        wedge(g, xl, xl + 2.0, top, p.fr if reach is None else reach, 0.0, H + 8.0, T, d=-1)

    def foot(g, xl, xr, y=0.0, eL=None, eR=None, HH=None):
        wedge(g, xl, xr, y, e if eL is None else eL, e if eR is None else eR, H if HH is None else HH, T, d=1)

    def bflag(g, xl, top, reach):
        wedge(g, xl, xl + 2.0, top, reach, 0.0, p.bt, p.bt2, d=-1)

    def bfoot(g, xl, xr, y, eL, eR):
        wedge(g, xl, xr, y, eL, eR, p.bt, p.bt2, d=1)

    def dot(g, x, y):
        g.diamond(x, y, p.dot[0], p.dot[1])

    def arch(g, x1, x2, spring, top, sv=v, sh=h, base=0.0):
        yc = ctrl_for(spring, spring, top - sh * 0.5, "max")
        stroke(g, [((x1, spring), (x1 + 18, yc), (x2 - 14, yc), (x2, spring)),
                   ((x2, spring), (x2, spring - 110), (x2, base + 110), (x2, base))], sv, sh, ts=JT, span=0.17)

    def cup(g, x1, x2, spring, bottom, top, sv=v, sh=h):
        yc = ctrl_for(spring, spring, bottom + sh * 0.5, "min")
        stroke(g, [((x1, top), (x1, top - 120), (x1, spring + 110), (x1, spring)),
                   ((x1, spring), (x1 + 14, yc), (x2 - 18, yc), (x2, spring))], sv, sh, te=JT, span=0.17)

    def bowl(g, x_in, x_far, y0, y1, sv=None, sh=None):
        """Half bowl attached to a stem at x_in, bulging out to x_far (either side)."""
        sv = v * 0.98 if sv is None else sv
        sh = h * 0.98 if sh is None else sh
        sgn = 1.0 if x_far > x_in else -1.0
        cyb = (y0 + y1) * 0.5
        xc = x_far - sgn * sv * 0.5
        yt = ctrl_for(y1 - 88, cyb, y1 + ov * 0.6 - sh * 0.5, "max")
        yb = ctrl_for(cyb, y0 + 88, y0 - ov * 0.6 + sh * 0.5, "min")
        stroke(g, [((x_in, y1 - 88), (x_in + sgn * 44, yt), (xc, yt), (xc, cyb)),
                   ((xc, cyb), (xc, yb), (x_in + sgn * 44, yb), (x_in, y0 + 88))], sv, sh, ts=JT + 0.08, te=JT + 0.08, span=0.1)

    rx = (OR - OL) * 0.5
    ry = xh * 0.5 + ov

    # ---------------------------------------------------------------- a
    g = GlyphCanvas(W)
    aL = OL
    ax = SR - hv
    g.rect(SR - v, 0, SR, xh - 166)
    yt = ctrl_for(xh - 88, xh - 168, xh + ov * 0.6 - h * 0.5, "max")
    stroke(g, [((aL + hv + 8, xh - 88), (aL + 98, yt), (ax, yt), (ax, xh - 168))], v, h, ts=1.12, span=0.24)
    bt_ = xh * 0.565
    sv2, sh2 = v * 0.96, h * 0.98
    yb = -ov * 0.7 + sh2 * 0.5
    stroke(g, [((ax - 2, bt_), (aL + sv2 * 0.5, bt_ + 14), (aL + sv2 * 0.5, yb), (cx - 22, yb)),
               ((cx - 22, yb), (ax - 62, yb), (ax - 12, 62), (ax, 136))], sv2, sh2, te=JT + 0.12, span=0.18)
    foot(g, SR - v, SR, 0, 0.0, e * 0.84)
    G["a"] = g

    # ---------------------------------------------------------------- b
    g = GlyphCanvas(W)
    g.rect(SL, 0, SL + v, asc)
    bowl(g, SL + v * 0.55, OR, 0, xh)
    flag(g, SL, asc)
    G["b"] = g

    # ---------------------------------------------------------------- c
    g = GlyphCanvas(W)
    arc(g, cx + 6, xh * 0.5, rx - hv, ry - h * 0.5, 38, 324, v, h, ts=1.14, te=1.0, span=0.22)
    G["c"] = g

    # ---------------------------------------------------------------- d
    g = GlyphCanvas(W)
    g.rect(SR - v, 0, SR, asc)
    bowl(g, SR - v * 0.55, OL, 0, xh)
    flag(g, SR - v, asc)
    foot(g, SR - v, SR, 0, 0.0, e)
    G["d"] = g

    # ---------------------------------------------------------------- e
    g = GlyphCanvas(W)
    ey = xh * 0.525
    a0 = -math.degrees(math.asin((xh * 0.5 - (ey - hb * 0.5)) / (ry - h * 0.5)))
    arc(g, cx, xh * 0.5, rx - hv, ry - h * 0.5, a0, 326, v, h)
    g.rect(OL + hv, ey - hb * 0.5, OR - hv * 0.35, ey + hb * 0.5)
    G["e"] = g

    # ---------------------------------------------------------------- f
    g = GlyphCanvas(W)
    fx = cx - 38
    yc = ctrl_for(610, asc - 40, asc + ov * 0.4 - h * 0.5, "max")
    stroke(g, [((fx, 0), (fx, 250), (fx, 480), (fx, 610)),
               ((fx, 610), (fx, yc), (fx + 112, yc), (fx + 240, asc - 40))], v, h, te=1.16, span=0.20,
           cuts=[LEFT(fx + 232)])
    g.rect(fx - hv - 108, xh - hb, fx + hv + 136, xh)
    bfoot(g, fx - hv, fx + hv, 0, 108, 108)
    g.center_x_in_cell()
    G["f"] = g

    # ---------------------------------------------------------------- g (spectacle)
    g = GlyphCanvas(W)
    gL, gR = OL - 4, OR + 4
    u_rx = (gR - gL) * 0.40
    u_cx = cx - 18
    u_cy, u_ry = 420.0, 150.0
    gv, gh = v * 0.88, h * 0.96
    g.ring(u_cx, u_cy, u_rx, u_ry, gv, gh, k=0.575)
    etop = u_cy + u_ry - 2.0
    ex0 = u_cx + u_rx * 0.42
    g.polygon([(ex0, etop), (gR - 14, etop), (gR - 14, etop - p.bt2), (ex0, etop - p.bt - 34)])
    stroke(g, [((u_cx - u_rx * 0.50, 296), (gL + 30, 236), (gL + 34, 122), (cx - 10, 68))], v * 0.78, gh)
    g.ring(cx, -52.0, (gR - gL) * 0.495, 150.0, gv, gh, k=0.585)
    G["g"] = g

    # g.ss03 - single-story
    g = GlyphCanvas(W)
    stem_x = SR - hv
    yb = ctrl_for(-68, desc + 40, desc - ov * 0.3 + h * 0.5, "min")
    stroke(g, [((stem_x, xh), (stem_x, 340), (stem_x, 60), (stem_x, -68)),
               ((stem_x, -68), (stem_x, yb), (cx + 10, yb), (OL + 50, desc + 40))], v, h, te=1.25, span=0.1)
    bowl(g, SR - v * 0.55, OL, 20, xh)
    G["g.ss03"] = g

    # ---------------------------------------------------------------- h
    g = GlyphCanvas(W)
    g.rect(SL, 0, SL + v, asc)
    arch(g, SL + hv, SR - hv, xh - 150, xh + ov * 0.4)
    flag(g, SL, asc)
    foot(g, SL, SL + v, 0, e, e * 0.8)
    foot(g, SR - v, SR, 0, e * 0.8, e)
    G["h"] = g

    # ---------------------------------------------------------------- i
    g = dotless_i(s)
    dot(g, cx + 2, 716)   # the centred stem stands at cx + 4; the dot sits 2 to its left
    G["i"] = g

    # ---------------------------------------------------------------- j
    g = GlyphCanvas(W)
    jx = cx + 66
    yb = ctrl_for(-70 if not bold else -36, desc + 40, desc - ov * 0.3 + h * 0.5, "min")
    j_ext = 42.0 if not bold else 22.0
    j_turn = -70.0 if not bold else -36.0  # where the stem starts to turn: the bold needs more room
    j_pull = 0.0 if not bold else 26.0
    stroke(g, [((jx, xh), (jx, 260), (jx, 40), (jx, j_turn)),
               ((jx, j_turn), (jx, yb), (cx - 6 - j_ext * 0.5 - j_pull, yb), (OL + 56 - j_ext, desc + 40))], v, h, te=1.18, span=0.18)
    bflag(g, jx - hv, xh, 174 + j_ext)
    dot(g, jx - 2, 716)
    g.center_x_in_cell()
    G["j"] = g

    # ---------------------------------------------------------------- k
    g = GlyphCanvas(W)
    g.rect(SL, 0, SL + v, asc)
    flag(g, SL, asc)
    foot(g, SL, SL + v, 0, e, e * 0.6)
    join_y = xh * 0.44
    # the arm, like the thin diagonals of w and x, does not follow h_stem: the non-bold one is
    # sturdier than its first cut (0.80) so that it holds up at terminal sizes
    arm = Bar((SR - 30, xh), (SL + v * 0.84, join_y - 26), v * (0.86 if not bold else 0.80))
    leg = Bar((cx - 38, join_y + 34), (SR - 24 if not bold else SR - 40, 0.0), v * 1.04)
    arm.draw(g)
    leg.draw(g)
    arm.head(g, 26, 32, H * 0.86, T)
    leg.foot(g, 22, 36 if not bold else 26, H, T)
    G["k"] = g

    # ---------------------------------------------------------------- l
    g = GlyphCanvas(W)
    lx = cx - 30
    yb = ctrl_for(190, 44, -ov * 0.6 + h * 0.5, "min")
    stroke(g, [((lx, asc), (lx, 560), (lx, 320), (lx, 190)),
               ((lx, 190), (lx, yb), (lx + 96, yb), (lx + 222, 44))], v, h, te=1.18, span=0.18)
    bflag(g, lx - hv, asc, 136)
    g.center_x_in_cell()
    G["l"] = g

    # ---------------------------------------------------------------- m
    g = GlyphCanvas(W)
    mL = 50.0 if not bold else 42.0
    m_e = 18.0 if not bold else 17.0  # reach of the outer flag and feet
    mR = W - mL
    sv = v * 0.82
    shm = h * 0.98
    x1 = mL + sv * 0.5
    x2 = cx
    x3 = mR - sv * 0.5
    g.rect(mL, 0, mL + sv, xh)
    for xa, xb, base in ((x1, x2, 0.0), (x2, x3, 0.0)):
        yc = ctrl_for(xh - 146, xh - 146, xh + ov * 0.4 - shm * 0.5, "max")
        stroke(g, [((xa, xh - 146), (xa + 12, yc), (xb - 12, yc), (xb, xh - 146)),
                   ((xb, xh - 146), (xb, 300), (xb, 110), (xb, base))], sv, shm, ts=JT, span=0.17)
    flag(g, mL, xh, m_e)
    foot(g, mL, mL + sv, 0, m_e, 0, HH=H * 0.84)
    foot(g, mR - sv, mR, 0, 0, m_e, HH=H * 0.84)
    G["m"] = g

    # ---------------------------------------------------------------- n
    g = GlyphCanvas(W)
    g.rect(SL, 0, SL + v, xh)
    arch(g, SL + hv, SR - hv, xh - 150, xh + ov * 0.4)
    flag(g, SL, xh)
    foot(g, SL, SL + v, 0, e, e * 0.8)
    foot(g, SR - v, SR, 0, e * 0.8, e)
    G["n"] = g

    # ---------------------------------------------------------------- o
    g = GlyphCanvas(W)
    g.ring(cx, xh * 0.5, rx, ry, v, h, k=p.k)
    G["o"] = g

    # ---------------------------------------------------------------- p
    g = GlyphCanvas(W)
    g.rect(SL, desc, SL + v, xh)
    bowl(g, SL + v * 0.55, OR, 0, xh)
    flag(g, SL, xh)
    foot(g, SL, SL + v, desc, e, e + 8)
    G["p"] = g

    # ---------------------------------------------------------------- q
    g = GlyphCanvas(W)
    g.rect(SR - v, desc, SR, xh)
    bowl(g, SR - v * 0.55, OL, 0, xh)
    foot(g, SR - v, SR, desc, e + 8, e)
    G["q"] = g

    # ---------------------------------------------------------------- r
    g = GlyphCanvas(W)
    rxl = 168.0 if not bold else 150.0
    rxc = rxl + hv
    g.rect(rxl, 0, rxl + v, xh)
    yc = ctrl_for(xh - 165, xh - 70, xh + ov * 0.5 - h * 0.5, "max")
    stroke(g, [((rxc, xh - 165), (rxc + 10, yc), (rxc + 170, yc), (rxc + 268, xh - 70))], v, h,
           ts=JT, te=1.22, span=0.2, cuts=[LEFT(rxc + 256)])
    flag(g, rxl, xh, 70)
    bfoot(g, rxl, rxl + v, 0, 78, 132)
    g.center_x_in_cell()
    G["r"] = g

    # ---------------------------------------------------------------- s
    g = GlyphCanvas(W)
    sL_, sR_ = OL + 14, OR - 14
    sv2, sh2 = v * 0.98, h * 1.0
    sl = sL_ + sv2 * 0.5
    sr = sR_ - sv2 * 0.5
    # Where the two bends hand over to the spine, and how far the spine's handles reach. The bold
    # stroke is wider than the regular bends allow (its inner edge would fold), so it turns later
    # and its spine runs straighter into the bends.
    s_top, s_bot, s_k1, s_k2 = (xh - 126, 134.0, 0.52, 0.54) if not bold else (xh - 144, 152.0, 0.48, 0.58)
    yt = ctrl_for(xh - 76, s_top, xh + ov * 0.7 - sh2 * 0.5, "max")
    yb = ctrl_for(s_bot, 72, -ov * 0.7 + sh2 * 0.5, "min")
    stroke(g, [((sr - 8, xh - 76), (sr - 42, yt), (sl + 6, yt), (sl + 6, s_top)),
               ((sl + 6, s_top), (sl + 8, xh * s_k1), (sr - 4, xh * s_k2), (sr - 2, s_bot)),
               ((sr - 2, s_bot), (sr, yb), (sl + 38, yb), (sl, 72))], sv2, sh2, ts=1.14, te=1.14, span=0.18)
    G["s"] = g

    # ---------------------------------------------------------------- t
    g = GlyphCanvas(W)
    tx = cx - 44
    yb = ctrl_for(190, 46, -ov * 0.6 + h * 0.5, "min")
    stroke(g, [((tx, xh + 10), (tx, 420), (tx, 300), (tx, 190)),
               ((tx, 190), (tx, yb), (tx + 98, yb), (tx + 228, 46))], v, h, te=1.18, span=0.18)
    slope = 0.92
    g.polygon([(tx - hv - 56, xh - 6), (tx + hv, xh - 6 + (v + 56) * slope), (tx + hv, xh - 20), (tx - hv - 56, xh - 20)])
    g.rect(tx - hv - 116, xh - hb, tx + hv + 152, xh)
    g.center_x_in_cell()
    G["t"] = g

    # ---------------------------------------------------------------- u
    g = GlyphCanvas(W)
    g.rect(SR - v, 0, SR, xh)
    cup(g, SL + hv, SR - hv, 150, -ov * 0.4, xh)
    flag(g, SL, xh)
    flag(g, SR - v, xh)
    foot(g, SR - v, SR, 0, 0.0, e)
    G["u"] = g

    # ---------------------------------------------------------------- v
    g = GlyphCanvas(W)
    vL, vR = 70.0, W - 70.0
    lw_, rw_ = v * 1.02, v * 0.72
    a = Bar((vL + lw_ * 0.5, xh), (cx + 2, 0.0), lw_, 62.0)
    b = Bar((vR - rw_ * 0.5, xh), (cx + 8, 0.0), rw_, 50.0)
    a.draw(g)
    b.draw(g)
    a.head(g, 32, 26, H * 0.9, T)
    b.head(g, 26, 32, H * 0.9, T)
    G["v"] = g

    # ---------------------------------------------------------------- w
    g = GlyphCanvas(W)
    wL = 48.0 if not bold else 41.0
    w_e = 17.0 if not bold else 16.0  # reach of the two outer serifs
    wR = W - wL
    wv = v * 0.82
    wh = v * (0.68 if not bold else 0.60)  # thin diagonals; the non-bold ones were 0.60, faint at terminal sizes
    q1 = wL + (wR - wL) * 0.262
    q3 = wL + (wR - wL) * 0.738
    peak = xh * 0.80
    b1 = Bar((wL + wv * 0.5, xh), (q1, 0.0), wv)
    b2 = Bar((cx, peak), (q1, 0.0), wh)
    b3 = Bar((cx, peak), (q3, 0.0), wv)
    b4 = Bar((wR - wh * 0.5, xh), (q3, 0.0), wh)
    for b_ in (b1, b2, b3, b4):
        b_.draw(g)
    b1.head(g, w_e, 16, H * 0.78, T)
    b4.head(g, 16, w_e, H * 0.78, T)
    G["w"] = g

    # ---------------------------------------------------------------- x
    g = GlyphCanvas(W)
    xL, xR = 82.0, W - 82.0
    xw, xn = v * 1.0, v * (0.78 if not bold else 0.70)  # the non-bold thin diagonal was 0.70
    a = Bar((xL + xw * 0.5, xh), (xR - xw * 0.5, 0.0), xw)
    b = Bar((xR - xn * 0.5, xh), (xL + xn * 0.5, 0.0), xn)
    a.draw(g)
    b.draw(g)
    a.head(g, 30, 20, H * 0.86, T)
    a.foot(g, 20, 30, H * 0.86, T)
    b.head(g, 20, 30, H * 0.86, T)
    b.foot(g, 30, 20, H * 0.86, T)
    G["x"] = g

    # ---------------------------------------------------------------- y
    g = GlyphCanvas(W)
    yL, yR = 70.0, W - 70.0
    lw_, rw_ = v * 1.0, v * 0.74
    tail_x = 204.0
    rb = Bar((yR - rw_ * 0.5, xh), (tail_x, desc), rw_)
    rb.draw(g)
    jy = 40.0
    tc = (yL + lw_ * 0.5, xh)
    dv = (rb.xc(jy) - tc[0], jy - tc[1])
    dl = math.hypot(*dv)
    du = (dv[0] / dl, dv[1] / dl)
    A = meet((yL, xh), (yL + dv[0], xh + dv[1]), rb.L0, rb.L1)
    B = meet((yL + lw_, xh), (yL + lw_ + dv[0], xh + dv[1]), rb.L0, rb.L1)
    g.polygon([(yL, xh), (yL + lw_, xh), (B[0] + du[0] * 30, B[1] + du[1] * 30), (A[0] + du[0] * 30, A[1] + du[1] * 30)])
    wedge(g, yL, yL + lw_, xh, 32, 26, H * 0.9, T, d=-1,
          il=yL + dv[0] / dv[1] * (-H * 0.9), ir=yL + lw_ + dv[0] / dv[1] * (-H * 0.9))
    rb.head(g, 26, 32, H * 0.9, T)
    wedge(g, rb.L1[0], rb.R1[0], desc, 84, 0, p.bt, p.bt2, d=1, il=rb.xl(desc + p.bt), ir=rb.xr(desc + p.bt))
    G["y"] = g

    # ---------------------------------------------------------------- z
    g = GlyphCanvas(W)
    zL, zR = 86.0, W - 86.0
    g.rect(zL, xh - hb, zR, xh)
    g.rect(zL, 0, zR, hb)
    g.diag_bar(zR - v * 0.52, xh - hb * 0.4, zL + v * 0.52, hb * 0.4, v * 0.98)
    beak(g, zL, xh, hb, 1, -1, 60, hb + 44)
    beak(g, zR, 0, hb, -1, 1, 60, hb + 44)
    G["z"] = g

    return G
