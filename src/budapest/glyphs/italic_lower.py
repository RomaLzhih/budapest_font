"""Cursive handwriting lowercase a-z, the skeleton of Budapest Mono Beitie's italic styles.

Inspired by European fountain-pen hotel guestbook calligraphy (Mendl's boxes &
Monsieur Gustave's handwritten notes), engineered to fill a 600-unit monospace
cell evenly with smooth entry/exit strokes and crisp screen legibility.
"""

from __future__ import annotations

from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def build_italic_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs: dict[str, GlyphCanvas] = {}
    v = s.v_stem
    thin = s.thin_stem
    nib = s.nib_angle_deg
    dot_r = 56.0 if not s.is_bold else 68.0

    def cstroke(
        g: GlyphCanvas,
        pts: list[tuple[float, float]],
        ts: float = 0.72,
        te: float = 0.72,
        cap_s: str = "round",
        cap_e: str = "round",
        tension: float = 0.52,
        weight_scale: float = 1.0,
    ) -> None:
        g.stroke_catmull(
            pts,
            v_stem=v * weight_scale,
            nib_angle_deg=nib,
            thin_stem=thin * weight_scale,
            start_cap=cap_s,
            end_cap=cap_e,
            taper_start=ts,
            taper_end=te,
            tension=tension,
        )

    # a — single-story cursive oval + upward exit flick (split cleanly, zero self-intersection)
    g = GlyphCanvas(s.advance)
    cstroke(g, [(464, 462), (350, 535), (200, 495), (108, 315), (116, 125),
                (220, 6), (355, 76), (446, 336)], ts=0.76, te=0.78)
    cstroke(g, [(478, 515), (430, 295), (392, 94), (425, 10), (522, 68)], ts=0.85, te=0.62)
    glyphs["a"] = g

    # b — looped tall ascender + open cursive bowl (split at loop apex & bottom, zero self-intersection)
    g = GlyphCanvas(s.advance)
    cstroke(g, [(140, 500), (255, 685), (320, 795), (262, 812), (192, 675)], ts=0.65, te=0.82)
    cstroke(g, [(262, 812), (192, 675), (142, 375), (108, 92), (212, 6),
                (376, 78), (455, 255)], ts=0.80, te=0.75)
    cstroke(g, [(376, 78), (455, 255), (426, 445), (308, 518), (170, 424)], ts=0.75, te=0.72)
    glyphs["b"] = g

    # c — sweeping open crescent with upward exit
    g = GlyphCanvas(s.advance)
    cstroke(g, [(462, 452), (368, 532), (212, 494), (114, 318), (122, 118),
                (240, 8), (408, 38), (502, 98)], ts=0.72, te=0.62)
    glyphs["c"] = g

    # d — oval bowl + sweeping ascender downstroke with exit flick
    g = GlyphCanvas(s.advance)
    cstroke(g, [(445, 436), (355, 530), (204, 495), (110, 310), (118, 120),
                (225, 6), (365, 80), (445, 340)], ts=0.75, te=0.75)
    cstroke(g, [(518, 798), (465, 520), (400, 108), (428, 10), (528, 72)], ts=0.78, te=0.62)
    glyphs["d"] = g

    # e — open calligraphic loop with smooth exit (split cleanly, zero self-intersection)
    g = GlyphCanvas(s.advance)
    cstroke(g, [(124, 234), (312, 294), (458, 404), (432, 522), (295, 532), (142, 415)], ts=0.72, te=0.78)
    cstroke(g, [(295, 532), (142, 415), (102, 198), (166, 26), (326, 8), (492, 90)], ts=0.78, te=0.62)
    glyphs["e"] = g

    # f — iconic sweeping cursive f extending cleanly above & below baseline
    g = GlyphCanvas(s.advance)
    cstroke(g, [(482, 745), (418, 814), (322, 774), (274, 548), (204, 138),
                (152, -138), (88, -210), (34, -172)], ts=0.72, te=0.68)
    cstroke(g, [(142, 496), (325, 514), (470, 524)], ts=0.72, te=0.72)
    glyphs["f"] = g

    # g — cursive oval + graceful closed descender ribbon loop (split cleanly, zero self-intersection)
    g = GlyphCanvas(s.advance)
    cstroke(g, [(468, 462), (355, 535), (205, 495), (116, 315), (130, 128),
                (240, 22), (376, 105), (456, 360)], ts=0.75, te=0.78)
    cstroke(g, [(482, 516), (425, 220), (365, -72), (265, -206), (132, -196)], ts=0.85, te=0.78)
    cstroke(g, [(265, -206), (132, -196), (102, -104), (215, -34), (500, 96)], ts=0.78, te=0.60)
    glyphs["g"] = g
    glyphs["g.ss03"] = g.copy()

    # h — looped tall ascender + flowing arch & exit flick (split at loop apex)
    g = GlyphCanvas(s.advance)
    cstroke(g, [(132, 512), (255, 704), (316, 804), (254, 814), (192, 662)], ts=0.65, te=0.82)
    cstroke(g, [(254, 814), (192, 662), (138, 318), (94, 16)], ts=0.80, te=0.82)
    cstroke(g, [(144, 290), (256, 495), (382, 526), (422, 410), (366, 118),
                (396, 14), (524, 84)], ts=0.65, te=0.62)
    glyphs["h"] = g

    # i — entry upstroke + slanted stem + exit flick + tilted dot
    g = GlyphCanvas(s.advance)
    cstroke(g, [(145, 422), (268, 520), (310, 514), (238, 215), (222, 54),
                (295, 10), (445, 86)], ts=0.65, te=0.62)
    g.dot_oval(358, 706, r=dot_r)
    glyphs["i"] = g

    # j — entry upstroke + descender sweep + dot
    g = GlyphCanvas(s.advance)
    cstroke(g, [(190, 434), (324, 520), (366, 510), (294, 158), (234, -112),
                (148, -208), (62, -178)], ts=0.65, te=0.65)
    g.dot_oval(408, 706, r=dot_r)
    glyphs["j"] = g

    # k — looped tall ascender + charming cursive ribbon knot & exit flick
    g = GlyphCanvas(s.advance)
    cstroke(g, [(126, 512), (248, 704), (308, 804), (248, 814), (186, 662)], ts=0.65, te=0.82)
    cstroke(g, [(248, 814), (186, 662), (132, 318), (88, 16)], ts=0.80, te=0.82)
    cstroke(g, [(146, 265), (292, 488), (432, 524), (470, 435), (370, 310),
                (235, 255)], ts=0.68, te=0.82)
    cstroke(g, [(235, 255), (345, 165), (410, 22), (522, 86)], ts=0.82, te=0.62)
    glyphs["k"] = g

    # l — tall calligraphic loop descending to smooth exit flick
    g = GlyphCanvas(s.advance)
    cstroke(g, [(165, 505), (296, 696), (358, 805), (294, 814), (232, 672)], ts=0.65, te=0.82)
    cstroke(g, [(294, 814), (232, 672), (172, 294), (168, 74), (245, 8), (425, 90)], ts=0.80, te=0.62)
    glyphs["l"] = g

    # m — three fluid cursive arches
    g = GlyphCanvas(s.advance)
    cstroke(g, [(48, 412), (114, 514), (94, 272), (62, 18)], ts=0.65, te=0.82, weight_scale=0.90)
    cstroke(g, [(94, 294), (174, 495), (266, 526), (286, 420), (244, 208), (218, 18)], ts=0.65, te=0.82, weight_scale=0.90)
    cstroke(g, [(254, 294), (346, 495), (436, 526), (462, 420), (415, 128), (436, 16), (548, 84)], ts=0.65, te=0.62, weight_scale=0.90)
    glyphs["m"] = g

    # n — two fluid cursive arches with entry & exit
    g = GlyphCanvas(s.advance)
    cstroke(g, [(92, 414), (174, 515), (144, 274), (104, 16)], ts=0.65, te=0.82)
    cstroke(g, [(148, 290), (256, 495), (378, 526), (418, 414), (362, 118), (392, 14), (524, 84)], ts=0.65, te=0.62)
    glyphs["n"] = g

    # o — tilted calligraphic oval (two smoothly overlapping halves, zero closure bump)
    g = GlyphCanvas(s.advance)
    cstroke(g, [(398, 494), (358, 528), (205, 492), (108, 310), (124, 114),
                (246, 8), (398, 56)], ts=0.78, te=0.78)
    cstroke(g, [(246, 8), (398, 56), (478, 236), (458, 438), (358, 528),
                (205, 492)], ts=0.78, te=0.78)
    glyphs["o"] = g

    # p — slanted descender + flowing cursive bowl
    g = GlyphCanvas(s.advance)
    cstroke(g, [(122, 424), (198, 520), (134, 120), (74, -206)], ts=0.65, te=0.78)
    cstroke(g, [(174, 346), (286, 516), (418, 526), (488, 384), (452, 162),
                (325, 14), (188, 44)], ts=0.72, te=0.72)
    glyphs["p"] = g

    # q — cursive oval + descender with subtle upward right flick
    g = GlyphCanvas(s.advance)
    cstroke(g, [(468, 462), (354, 534), (204, 494), (112, 312), (122, 122),
                (232, 12), (374, 92), (456, 355)], ts=0.75, te=0.78)
    cstroke(g, [(482, 515), (420, 180), (344, -202), (455, -145)], ts=0.84, te=0.62)
    glyphs["q"] = g

    # r — graceful European cursive shoulder
    g = GlyphCanvas(s.advance)
    cstroke(g, [(112, 414), (208, 525), (264, 516), (224, 315), (162, 16)], ts=0.65, te=0.82)
    cstroke(g, [(224, 330), (322, 496), (438, 526), (506, 464)], ts=0.72, te=0.68)
    glyphs["r"] = g

    # s — sinuous cursive s
    g = GlyphCanvas(s.advance)
    cstroke(g, [(446, 464), (358, 532), (225, 495), (194, 384), (312, 274),
                (428, 174), (388, 44), (245, 8), (106, 56)], ts=0.72, te=0.68)
    glyphs["s"] = g

    # t — tall calligraphic stem curving out + poised angled crossbar
    g = GlyphCanvas(s.advance)
    cstroke(g, [(358, 738), (296, 410), (234, 98), (286, 10), (452, 80)], ts=0.78, te=0.62)
    cstroke(g, [(132, 504), (320, 524), (470, 532)], ts=0.72, te=0.72)
    glyphs["t"] = g

    # u — twin cursive bowls with exit flick
    g = GlyphCanvas(s.advance)
    cstroke(g, [(102, 418), (184, 520), (148, 208), (164, 44), (266, 10),
                (392, 145), (468, 516)], ts=0.65, te=0.78)
    cstroke(g, [(468, 516), (416, 224), (388, 64), (428, 10), (534, 82)], ts=0.82, te=0.62)
    glyphs["u"] = g

    # v — flowing cursive V with lifted final serif flourish
    g = GlyphCanvas(s.advance)
    cstroke(g, [(102, 420), (182, 518), (170, 238), (226, 18), (358, 195),
                (468, 515), (526, 482)], ts=0.65, te=0.68)
    glyphs["v"] = g

    # w — twin cursive scoops with lifted finish
    g = GlyphCanvas(s.advance)
    cstroke(g, [(58, 425), (122, 516), (112, 225), (165, 22), (275, 195), (318, 475)],
            ts=0.65, te=0.76, weight_scale=0.90)
    cstroke(g, [(318, 475), (298, 220), (352, 22), (468, 210), (528, 512), (562, 484)],
            ts=0.76, te=0.66, weight_scale=0.90)
    glyphs["w"] = g

    # x — flowing cursive S-downstroke crossed by graceful diagonal upstroke
    g = GlyphCanvas(s.advance)
    cstroke(g, [(112, 424), (216, 518), (320, 258), (406, 22), (520, 86)], ts=0.65, te=0.62)
    cstroke(g, [(482, 488), (315, 265), (116, 14)], ts=0.72, te=0.72)
    glyphs["x"] = g

    # y — cursive u-cup flowing into closed descender ribbon loop (split cleanly)
    g = GlyphCanvas(s.advance)
    cstroke(g, [(102, 418), (184, 520), (154, 204), (174, 44), (276, 14),
                (396, 150), (470, 516)], ts=0.65, te=0.78)
    cstroke(g, [(470, 516), (412, 200), (346, -80), (246, -206), (124, -196)], ts=0.82, te=0.78)
    cstroke(g, [(246, -206), (124, -196), (100, -106), (210, -34), (496, 96)], ts=0.78, te=0.60)
    glyphs["y"] = g

    # z — graceful cursive z with sweeping bottom tail
    g = GlyphCanvas(s.advance)
    cstroke(g, [(145, 456), (295, 525), (465, 512), (310, 265), (115, 38),
                (260, 12), (415, 16), (518, 72)], ts=0.68, te=0.64)
    glyphs["z"] = g

    return glyphs
