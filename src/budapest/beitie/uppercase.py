"""Beitie upright uppercase A-Z."""

from __future__ import annotations

from budapest.beitie.kit import LEFT, RIGHT, Bar, Proportions, beak, ctrl_for, lerp_x, wedge
from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Proportions(s)
    stroke, arc = p.stroke, p.arc  # kit.stroke / kit.arc with this style's flare
    v, h, hv = p.v, p.h, p.hv
    cap, ov, cx, W = p.cap, p.ov, p.cx, p.W
    CL, CR, COL, COR = p.CL, p.CR, p.COL, p.COR
    e, H, T = p.e, p.H, p.T
    ei = e * 0.76
    eo = e * 0.9   # outer serif of a stem that stands at the edge of the cell
    hb = p.hb
    mid = cap * 0.52
    bold = s.is_bold
    G: dict[str, GlyphCanvas] = {}

    def foot(g, xl, xr, eL=e, eR=e, y=0.0):
        wedge(g, xl, xr, y, eL, eR, H, T, d=1)

    def head(g, xl, xr, eL=e, eR=e, y=cap):
        wedge(g, xl, xr, y, eL, eR, H, T, d=-1)

    def bhead(g, xl, xr, eL, eR, y=cap):
        wedge(g, xl, xr, y, eL, eR, p.bt, p.bt2, d=-1)

    def bfoot(g, xl, xr, eL, eR, y=0.0):
        wedge(g, xl, xr, y, eL, eR, p.bt, p.bt2, d=1)

    bk_w, bk_d = 62.0, hb + 46.0

    # A
    g = GlyphCanvas(W)
    AL, AR = 58.0, W - 58.0
    lw, rw = v * 0.80, v * 1.04
    lo0, lo1 = (AL, 0.0), (cx - 36, cap)          # left stroke, outer edge
    li0, li1 = (AL + lw, 0.0), (cx + 10, cap)     # left stroke, inner edge
    ro0, ro1 = (AR, 0.0), (cx + 36, cap)
    ri0, ri1 = (AR - rw, 0.0), (cx - 26, cap)
    g.polygon([lo0, li0, li1, lo1])
    g.polygon([ro0, ri0, ri1, ro1])
    by = cap * 0.30
    g.rect(lerp_x(li0, li1, by) - 10, by - hb * 0.46, lerp_x(ri0, ri1, by) + 10, by + hb * 0.46)
    wedge(g, AL, AL + lw, 0, 28, 28, H, T, 1, il=lerp_x(lo0, lo1, H), ir=lerp_x(li0, li1, H))
    wedge(g, AR - rw, AR, 0, 28, 28, H, T, 1, il=lerp_x(ri0, ri1, H), ir=lerp_x(ro0, ro1, H))
    G["A"] = g

    # B
    g = GlyphCanvas(W)
    BL, BR = CL + 8, CR + 8
    g.rect(BL, 0, BL + v, cap)
    split = cap * 0.53
    ux, lx = cx + 2, cx + 12
    g.rect(BL, cap - h, ux + 8, cap)
    g.rect(BL, split - h * 0.5, lx + 8, split + h * 0.5)
    g.rect(BL, 0, lx + 8, h)
    g.stroke_arc(ux, (split + cap - h * 0.5) * 0.5, (BR - 24) - ux - hv, (cap - h * 0.5 - split) * 0.5, -90, 90, v, h)
    g.stroke_arc(lx, (split + h * 0.5) * 0.5, BR - lx - hv, (split - h * 0.5) * 0.5, -90, 90, v, h)
    head(g, BL, BL + v, eo, 0)
    foot(g, BL, BL + v, eo, 0)
    G["B"] = g

    # C
    g = GlyphCanvas(W)
    rx = (COR - COL) * 0.5
    ry = cap * 0.5 + ov
    arc(g, cx + 8, cap * 0.5, rx - hv, ry - h * 0.5, 40, 320, v, h, ts=1.12, te=1.0, span=0.22)
    G["C"] = g

    # D
    g = GlyphCanvas(W)
    DL, DR = CL + 2, COR - 6
    g.rect(DL, 0, DL + v, cap)
    bx = cx - 26
    g.rect(DL, cap - h, bx + 8, cap)
    g.rect(DL, 0, bx + 8, h)
    g.stroke_arc(bx, cap * 0.5, DR - bx - hv, cap * 0.5 - h * 0.5, -90, 90, v, h)
    head(g, DL, DL + v, eo, 0)
    foot(g, DL, DL + v, eo, 0)
    G["D"] = g

    # E
    g = GlyphCanvas(W)
    EL, ER = CL + 16, CR + 8
    g.rect(EL, 0, EL + v, cap)
    g.rect(EL, cap - hb, ER, cap)
    g.rect(EL, mid - hb * 0.5, ER - 58, mid + hb * 0.5)
    g.rect(EL, 0, ER, hb)
    beak(g, ER, cap, hb, -1, -1, bk_w, bk_d)
    beak(g, ER, 0, hb, -1, 1, bk_w, bk_d)
    mx = ER - 58
    g.polygon([(mx, mid + hb * 0.5 + 16), (mx, mid - hb * 0.5 - 16), (mx - 44, mid - hb * 0.5), (mx - 44, mid + hb * 0.5)])
    head(g, EL, EL + v, eo, 0)
    foot(g, EL, EL + v, eo, 0)
    G["E"] = g

    # F
    g = GlyphCanvas(W)
    FL, FR = CL + 20, CR
    g.rect(FL, 0, FL + v, cap)
    g.rect(FL, cap - hb, FR, cap)
    g.rect(FL, mid - hb * 0.5, FR - 62, mid + hb * 0.5)
    beak(g, FR, cap, hb, -1, -1, bk_w, bk_d)
    mx = FR - 62
    g.polygon([(mx, mid + hb * 0.5 + 16), (mx, mid - hb * 0.5 - 16), (mx - 44, mid - hb * 0.5), (mx - 44, mid + hb * 0.5)])
    head(g, FL, FL + v, eo, 0)
    foot(g, FL, FL + v, eo, e + 30)
    G["F"] = g

    # G
    g = GlyphCanvas(W)
    gy = cap * 0.47
    gcx = cx + 2
    arc(g, gcx, cap * 0.5, rx - hv, ry - h * 0.5, 40, 357, v, h, ts=1.12, span=0.22)
    g.rect(cx + 14, gy - hb, gcx + rx - hv * 0.55, gy)
    G["G"] = g

    # H
    g = GlyphCanvas(W)
    g.rect(CL, 0, CL + v, cap)
    g.rect(CR - v, 0, CR, cap)
    g.rect(CL, mid - hb * 0.5, CR, mid + hb * 0.5)
    for xl, xr, a, b in ((CL, CL + v, eo, ei), (CR - v, CR, ei, eo)):
        head(g, xl, xr, a, b)
        foot(g, xl, xr, a, b)
    G["H"] = g

    # I
    g = GlyphCanvas(W)
    g.rect(cx - hv, 0, cx + hv, cap)
    bhead(g, cx - hv, cx + hv, 150, 150)
    bfoot(g, cx - hv, cx + hv, 150, 150)
    G["I"] = g

    # J
    g = GlyphCanvas(W)
    jx = CR - 66 - hv
    yb = ctrl_for(170, 92, -ov * 0.8 + h * 0.5, "min")
    stroke(g, [((jx, cap), (jx, 480), (jx, 260), (jx, 170)),
               ((jx, 170), (jx, yb), (COL + 112, yb), (COL + 36, 92))], v, h, te=1.16, span=0.12)
    bhead(g, jx - hv, jx + hv, 156, 40)
    g.center_x_in_cell()
    G["J"] = g

    # K
    g = GlyphCanvas(W)
    KL = CL
    g.rect(KL, 0, KL + v, cap)
    join = cap * 0.44
    arm_x, arm_e = (CR - 30, 30) if not bold else (CR - 42, 22)   # where the arm ends, reach of its serif
    arm = Bar((arm_x, cap), (KL + v * 0.80, join - 30), v * 0.86)
    leg_x, leg_e = (CR - 26, 26) if not bold else (CR - 52, 24)   # where the leg lands, reach of its foot
    leg = Bar((cx - 38, join + 44), (leg_x, 0.0), v * 1.04)
    arm.draw(g)
    leg.draw(g)
    head(g, KL, KL + v, eo, ei)
    foot(g, KL, KL + v, eo, ei)
    arm.head(g, 24, arm_e, H * 0.9, T)
    leg.foot(g, 22, leg_e, H, T)
    G["K"] = g

    # L
    g = GlyphCanvas(W)
    LL, LR = CL + 24, CR + 2
    g.rect(LL, 0, LL + v, cap)
    g.rect(LL, 0, LR, hb)
    beak(g, LR, 0, hb, -1, 1, bk_w + 2, bk_d + 6)
    head(g, LL, LL + v, eo, e)
    foot(g, LL, LL + v, eo, 0)
    G["L"] = g

    # M
    g = GlyphCanvas(W)
    ML = 48.0 if not bold else 41.0
    m_e = 16.0   # reach of the outer serifs
    MR = W - ML
    sl_, sr_ = v * 0.76, v * 0.92
    g.rect(ML, 0, ML + sl_, cap)
    g.rect(MR - sr_, 0, MR, cap)
    w1, w2 = v * 0.96, v * 0.70
    Bar((ML + w1 * 0.5, cap), (cx, 196.0), w1, w1 * 0.9).draw(g)
    Bar((MR - w2 * 0.5, cap), (cx, 196.0), w2, w1 * 0.9).draw(g)
    wedge(g, ML, ML + sl_, cap, m_e, 0, H * 0.9, T, d=-1)
    wedge(g, MR - sr_, MR, cap, 0, m_e, H * 0.9, T, d=-1)
    wedge(g, ML, ML + sl_, 0, m_e, 18, H * 0.9, T, d=1)
    wedge(g, MR - sr_, MR, 0, 18, m_e, H * 0.9, T, d=1)
    G["M"] = g

    # N
    g = GlyphCanvas(W)
    ns = v * 0.80
    dw = v * 1.06
    g.rect(CL, 0, CL + ns, cap)
    g.rect(CR - ns, 0, CR, cap)
    Bar((CL + dw * 0.5, cap), (CR - dw * 0.5, 0.0), dw).draw(g)
    wedge(g, CL, CL + ns, cap, eo, 0, H, T, d=-1)
    foot(g, CL, CL + ns, e * 0.9, e * 0.9)
    head(g, CR - ns, CR, e * 0.9, e * 0.9)
    G["N"] = g

    # O
    g = GlyphCanvas(W)
    g.ring(cx, cap * 0.5, rx, ry, v, h, k=p.k)
    G["O"] = g

    # P
    g = GlyphCanvas(W)
    PL, PR = CL + 8, CR + 10
    g.rect(PL, 0, PL + v, cap)
    split = cap * 0.44
    bx = cx + 4
    g.rect(PL, cap - h, bx + 8, cap)
    g.rect(PL, split, bx + 8, split + h)
    g.stroke_arc(bx, (split + cap) * 0.5, PR - bx - hv, (cap - split - h) * 0.5, -90, 90, v, h)
    head(g, PL, PL + v, eo, 0)
    foot(g, PL, PL + v, eo, e + 24)
    G["P"] = g

    # Q
    g = GlyphCanvas(W)
    g.ring(cx, cap * 0.5, rx, ry, v, h, k=p.k)
    # tail: a single blade that leaves the bottom of the bowl and widens as it goes
    g.polygon([(cx - 30, 10), (cx + 50, 54), (COR + 16, -96), (COR - 44, -134)])
    G["Q"] = g

    # R
    g = GlyphCanvas(W)
    RL, RR = CL + 4, CR - 8
    g.rect(RL, 0, RL + v, cap)
    split = cap * 0.46
    bx = cx
    g.rect(RL, cap - h, bx + 8, cap)
    g.rect(RL, split, bx + 8, split + h)
    g.stroke_arc(bx, (split + cap) * 0.5, RR - bx - hv, (cap - split - h) * 0.5, -90, 90, v, h)
    leg_x, leg_e = (CR - 26, 26) if not bold else (CR - 52, 24)   # as in K
    leg = Bar((cx + 6, split + h * 0.5), (leg_x, 0.0), v * 1.04)
    leg.draw(g)
    leg.foot(g, 20, leg_e, H, T)
    head(g, RL, RL + v, eo, 0)
    foot(g, RL, RL + v, eo, ei)
    G["R"] = g

    # S
    g = GlyphCanvas(W)
    SLc, SRc = COL + 24, COR - 24
    sv2, sh2 = v * 0.98, h * 0.98
    sl = SLc + sv2 * 0.5
    sr = SRc - sv2 * 0.5
    # where the two bends hand over to the spine: the bold needs more room to turn
    s_top, s_bot = (cap - 158, 168.0) if not bold else (cap - 182, 192.0)
    yt = ctrl_for(cap - 96, s_top, cap + ov * 0.8 - sh2 * 0.5, "max")
    yb = ctrl_for(s_bot, 96, -ov * 0.8 + sh2 * 0.5, "min")
    stroke(g, [((sr - 10, cap - 96), (sr - 52, yt), (sl + 10, yt), (sl + 10, s_top)),
               ((sl + 10, s_top), (sl + 12, cap * 0.53), (sr - 6, cap * 0.55), (sr - 4, s_bot)),
               ((sr - 4, s_bot), (sr - 2, yb), (sl + 48, yb), (sl + 2, 96))], sv2, sh2, ts=1.10, te=1.10, span=0.18)
    G["S"] = g

    # T
    g = GlyphCanvas(W)
    TL, TR = 54.0, W - 54.0
    g.rect(cx - hv, 0, cx + hv, cap)
    g.rect(TL, cap - hb, TR, cap)
    beak(g, TL, cap, hb, 1, -1, bk_w + 2, bk_d + 6)
    beak(g, TR, cap, hb, -1, -1, bk_w + 2, bk_d + 6)
    bfoot(g, cx - hv, cx + hv, 90, 90)
    G["T"] = g

    # U
    g = GlyphCanvas(W)
    x1, x2 = CL + hv, CR - hv
    yc = ctrl_for(215, 215, -ov * 0.8 + h * 0.5, "min")
    stroke(g, [((x1, cap), (x1, 480), (x1, 320), (x1, 215)),
               ((x1, 215), (x1, yc), (x2, yc), (x2, 215)),
               ((x2, 215), (x2, 320), (x2, 480), (x2, cap))], v, h)
    head(g, CL, CL + v, eo, ei)
    head(g, CR - v, CR, ei, eo)
    G["U"] = g

    # V
    g = GlyphCanvas(W)
    VL, VR = 54.0, W - 54.0
    lw, rw = v * 1.04, v * 0.80
    a = Bar((VL + lw * 0.5, cap), (cx + 2, 0.0), lw, 64.0)
    b = Bar((VR - rw * 0.5, cap), (cx + 8, 0.0), rw, 52.0)
    a.draw(g)
    b.draw(g)
    a.head(g, 24, 26, H, T)
    b.head(g, 26, 24, H, T)
    G["V"] = g

    # W
    g = GlyphCanvas(W)
    WL = 44.0 if not bold else 39.0
    WR = W - WL
    wv, wh = v * 0.84, v * (0.70 if not bold else 0.64)  # the non-bold thin diagonals were 0.64
    q1 = WL + (WR - WL) * 0.262
    q3 = WL + (WR - WL) * 0.738
    peak = cap * 0.70
    b1 = Bar((WL + wv * 0.5, cap), (q1, 0.0), wv)
    b2 = Bar((cx, peak), (q1, 0.0), wh)
    b3 = Bar((cx, peak), (q3, 0.0), wv)
    b4 = Bar((WR - wh * 0.5, cap), (q3, 0.0), wh)
    for b_ in (b1, b2, b3, b4):
        b_.draw(g)
    b1.head(g, 14, 16, H * 0.8, T)
    b4.head(g, 16, 14, H * 0.8, T)
    G["W"] = g

    # X
    g = GlyphCanvas(W)
    XL, XR = 64.0, W - 64.0
    xw, xn = v * 1.02, v * 0.78
    a = Bar((XL + xw * 0.5, cap), (XR - xw * 0.5, 0.0), xw)
    b = Bar((XR - xn * 0.5, cap), (XL + xn * 0.5, 0.0), xn)
    a.draw(g)
    b.draw(g)
    a.head(g, 28, 22, H, T)
    a.foot(g, 22, 28, H, T)
    b.head(g, 22, 28, H, T)
    b.foot(g, 28, 22, H, T)
    G["X"] = g

    # Y
    g = GlyphCanvas(W)
    YL, YR = 56.0, W - 56.0
    lw, rw = v * 1.0, v * 0.80
    split = cap * 0.42
    g.rect(cx - hv, 0, cx + hv, split + 26)
    a = Bar((YL + lw * 0.5, cap), (cx - 2, split), lw, v)
    b = Bar((YR - rw * 0.5, cap), (cx + 4, split), rw, v * 0.92)
    a.draw(g)
    b.draw(g)
    a.head(g, 26, 26, H, T)
    b.head(g, 26, 26, H, T)
    bfoot(g, cx - hv, cx + hv, 84, 84)
    G["Y"] = g

    # Z
    g = GlyphCanvas(W)
    ZL, ZR = 68.0, W - 68.0
    g.rect(ZL, cap - hb, ZR, cap)
    g.rect(ZL, 0, ZR, hb)
    g.diag_bar(ZR - v * 0.56, cap - hb * 0.4, ZL + v * 0.56, hb * 0.4, v * 1.04)
    beak(g, ZL, cap, hb, 1, -1, bk_w, bk_d)
    beak(g, ZR, 0, hb, -1, 1, bk_w, bk_d)
    G["Z"] = g

    return G
