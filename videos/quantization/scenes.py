"""Quantization types for LLMs, and what each one is for.

Render one:   .venv/bin/manim -ql --media_dir media/quantization videos/quantization/scenes.py S4_Formats
Render all:   .venv/bin/python -m explainer.build quantization
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from manim import *  # noqa: E402,F403

from explainer import style as S  # noqa: E402
from explainer.components import ExplainerScene, text  # noqa: E402
from videos.quantization.narration import NARRATION  # noqa: E402

# ── Colour ledger (see script.md) ────────────────────────────────────────
C_W = S.BLUE          # original weights, full precision
C_Q = S.TEAL          # quantized codes / levels
C_S = S.YELLOW        # the scale, the key idea
C_ERR = S.RED         # error, outliers, costs
C_ACT = S.PURPLE      # activations and the KV cache
C_USE = S.GREEN       # "use it for"


# ── Shared helpers ───────────────────────────────────────────────────────
def centered(s: str, size: int, color: str = S.WHITE, **kw) -> VGroup:
    """Multi-line text with every line centred (Text alone left-aligns them)."""
    return VGroup(*[text(line, size, color, **kw) for line in s.split("\n")]) \
        .arrange(DOWN, buff=size * 0.005)


def box(w: float, h: float, color: str, fill: float = 0.2, stroke: float = 2.5) -> Rectangle:
    return Rectangle(width=w, height=h, stroke_color=color, stroke_width=stroke,
                     fill_color=color, fill_opacity=fill)


def card(label: str, color: str, w: float, h: float, size: int = 24, fill: float = 0.18) -> VGroup:
    """Box with centred text; the text shrinks to fit."""
    r = box(w, h, color, fill)
    t = centered(label, size)
    if t.width > w - 0.2:
        t.scale_to_fit_width(w - 0.2)
    if t.height > h - 0.12:
        t.scale_to_fit_height(h - 0.12)
    t.move_to(r)
    return VGroup(r, t)


def heading(s: str, color: str = S.WHITE, size: int = 34) -> Text:
    return text(s, size, color).to_edge(UP, buff=S.EDGE_BUFF)


def use_tag(s: str) -> VGroup:
    """The 'what is it for' banner, always green, always at the bottom."""
    t = centered(s, 26, S.WHITE)
    r = RoundedRectangle(corner_radius=0.15, width=t.width + 0.6, height=t.height + 0.35,
                         stroke_color=C_USE, stroke_width=2.5, fill_color=C_USE, fill_opacity=0.14)
    t.move_to(r)
    return VGroup(r, t).to_edge(DOWN, buff=0.3)


def line_h(x0: float, x1: float, y: float, color: str = S.GREY, width: float = 2.5) -> Line:
    return Line([x0, y, 0], [x1, y, 0], color=color, stroke_width=width)


def ticks(xs, y: float, color: str = C_Q, h: float = 0.3, width: float = 3) -> VGroup:
    return VGroup(*[Line([x, y - h / 2, 0], [x, y + h / 2, 0], color=color, stroke_width=width)
                    for x in xs])


class Beats(ExplainerScene):
    def lines(self):
        return iter(NARRATION[type(self).__name__])

    def clear_stage(self, keep=(), run_time: float = 0.5):
        gone = [m for m in self.mobjects if m not in keep]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)


# ── 1. Hook ──────────────────────────────────────────────────────────────
class S1_Hook(Beats):
    def construct(self):
        say = self.lines()
        names = ["BF16", "FP8", "INT8", "NF4", "AWQ", "GPTQ", "Q4_K_M", "MXFP4"]
        tags = VGroup(*[card(n, C_Q, 2.6, 0.9, 30) for n in names]) \
            .arrange_in_grid(2, 4, buff=0.35).move_to([0, -0.2, 0])
        top = text("one model, many versions", 36).to_edge(UP, buff=0.8)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(top), run_time=0.8)
            self.wait(t.duration * 0.3)
            for c in tags:
                self.play(FadeIn(c, shift=UP * 0.2), run_time=0.45)

        self.clear_stage()
        eq = text("70 billion weights × 16 bits = 140 GB", 36, C_W).to_edge(UP, buff=0.7)
        x0, k = -3.2, 0.062

        def bar(label, gb, color, y):
            b = box(gb * k, 0.6, color, 0.75, 0).move_to([x0, y, 0], aligned_edge=LEFT)
            lab = text(label, 24, color).next_to([x0, y, 0], LEFT, buff=0.3)
            val = text(f"{gb} GB", 24).next_to(b, RIGHT, buff=0.2)
            return VGroup(lab, b, val)

        model = bar("the model", 140, C_W, 0.9)
        dc = bar("data center GPU", 80, S.GREY, -0.3)
        game = bar("gaming card", 24, S.GREY, -1.5)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(eq), run_time=1.0)
            self.play(FadeIn(model), run_time=0.8)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(dc), run_time=0.7)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(game), run_time=0.7)

        q = text("fewer bits per number: which kind?", 38, C_S).to_edge(DOWN, buff=0.8)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(q, shift=UP * 0.2), run_time=0.8)
            self.wait(t.duration * 0.35)
            self.clear_stage()
            title = VGroup(text("Quantization", 72, C_S, weight="BOLD"),
                           text("the types, and what each one is for", 30)) \
                .arrange(DOWN, buff=0.35)
            self.play(FadeIn(title, shift=UP * 0.3), run_time=1.0)


# ── 2. The basic move ────────────────────────────────────────────────────
class S2_Round(Beats):
    def construct(self):
        say = self.lines()
        xs = [-2.0, 0.2, 2.4, 4.6]
        ys = [2.0, 0.55, -0.9, -2.35]

        def label(s, y, color):
            return text(s, 24, color).move_to([-4.9, y, 0])

        def row(vals, y, color, w=1.7):
            return VGroup(*[card(v, color, w, 0.8, 28).move_to([x, y, 0]) for x, v in zip(xs, vals)])

        weights = row(["0.423", "-1.270", "0.036", "0.814"], ys[0], C_W)
        wl = label("weights", ys[0], C_W)
        rng = text("INT8 code: a whole number from -127 to 127", 26, C_Q).move_to([0.4, 0.55, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(wl), *[FadeIn(c) for c in weights], run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(rng), run_time=0.8)

        scale = text("scale s = 1.27 ÷ 127 = 0.01", 30, C_S).move_to([0.4, 3.25, 0])
        codes = row(["42", "-127", "4", "81"], ys[1], C_Q)
        cl = label("code = round(w ÷ s)", ys[1], C_Q)
        with self.narrate(next(say)) as t:
            self.play(FadeOut(rng), FadeIn(scale), run_time=0.8)
            self.wait(t.duration * 0.45)
            self.play(FadeIn(cl), *[TransformFromCopy(w, c) for w, c in zip(weights, codes)],
                      run_time=1.6)

        back = row(["0.420", "-1.270", "0.040", "0.810"], ys[2], S.WHITE)
        bl = label("back: code × s", ys[2], S.WHITE)
        err = row(["0.003", "0.000", "0.004", "0.004"], ys[3], C_ERR)
        el = label("error", ys[3], C_ERR)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(bl), *[TransformFromCopy(c, b) for c, b in zip(codes, back)],
                      run_time=1.4)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(el), FadeIn(err), run_time=0.8)

        scale4 = text("4 bits: s = 1.27 ÷ 7 = 0.181", 30, C_S).move_to(scale)
        codes4 = row(["2", "-7", "0", "4"], ys[1], C_Q)
        back4 = row(["0.363", "-1.270", "0.000", "0.726"], ys[2], S.WHITE)
        err4 = row(["0.060", "0.000", "0.036", "0.088"], ys[3], C_ERR)
        with self.narrate(next(say)) as t:
            self.play(Transform(scale, scale4), run_time=0.8)
            self.wait(t.duration * 0.2)
            self.play(Transform(codes, codes4), run_time=0.8)
            self.play(Transform(back, back4), Transform(err, err4), run_time=1.0)
            self.wait(t.duration * 0.15)
            self.play(Indicate(back[2], color=C_ERR, scale_factor=1.2), run_time=1.2)

        self.clear_stage()
        sym = VGroup(text("symmetric", 28, C_S).move_to([0, 2.7, 0]),
                     line_h(-6, 6, 1.6),
                     ticks([i * 0.8 for i in range(-7, 8)], 1.6),
                     VGroup(*[Dot([x, 1.6, 0], color=C_W, radius=0.09)
                              for x in (-4.6, -2.1, -0.5, 0.9, 2.7, 4.9)]),
                     text("0", 24).move_to([0, 1.0, 0]))
        pos = (0.7, 1.4, 1.9, 2.6, 3.8, 5.3)
        lop_dots = VGroup(*[Dot([x, -1.2, 0], color=C_W, radius=0.09) for x in pos])
        lop_line = line_h(-6, 6, -1.2)
        wasted = ticks([i * 0.8 for i in range(-7, 8)], -1.2)
        shifted = ticks(list(np.linspace(0.7, 5.3, 15)), -1.2)
        zero = text("0", 24).move_to([0, -1.8, 0])
        eq = MathTex(r"w \approx s\,(q - z)", font_size=56, color=S.WHITE).move_to([-3.4, -2.8, 0])
        znote = text("z = zero point", 26, C_S).move_to([0.6, -2.8, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(sym), run_time=1.0)
            self.wait(t.duration * 0.2)
            self.play(FadeIn(lop_line), FadeIn(lop_dots), FadeIn(wasted), FadeIn(zero), run_time=0.8)
            self.wait(t.duration * 0.15)
            name = text("asymmetric", 28, C_S).move_to([0, -0.2, 0])
            self.play(Transform(wasted, shifted), FadeIn(name), run_time=1.5)
            self.play(Write(eq), FadeIn(znote), run_time=1.2)


# ── 3. Outliers and granularity ──────────────────────────────────────────
class S3_Outliers(Beats):
    def construct(self):
        say = self.lines()
        small = [0.423, -1.270, 0.036, 0.814]
        y = 0.0
        u0, u1 = 4.4, 0.45                 # scene units per 1.0 of weight
        s0, s1 = 1.27 / 7, 12.7 / 7        # 4-bit scales

        head = heading("4-bit codes on a number line", S.WHITE, 30)
        axis = line_h(-6.4, 6.4, y)
        tk = ticks([k * s0 * u0 for k in range(-7, 8)], y, C_Q, 0.45)
        dots = VGroup(*[Dot([w * u0, y, 0], color=C_W, radius=0.11) for w in small])
        step = text("step = 0.181", 30, C_S).move_to([0, -1.2, 0])
        out = Dot([12.7 * u1, y, 0], color=C_ERR, radius=0.13)
        out_lab = text("12.7", 30, C_ERR).next_to(out, UP, buff=0.45)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(axis), FadeIn(tk), FadeIn(dots), FadeIn(step), run_time=1.0)
            self.wait(t.duration * 0.3)
            out.move_to([6.4, 1.6, 0])
            out_lab.next_to(out, LEFT, buff=0.25)
            self.play(FadeIn(out), FadeIn(out_lab), run_time=1.0)

        new_tk = ticks([k * s1 * u1 for k in range(-7, 8)], y, C_Q, 0.45)
        step1 = text("step = 1.81", 30, C_S).move_to(step)
        zeros = text("3 of the 4 small weights become 0", 28, C_ERR).move_to([0, -2.2, 0])
        with self.narrate(next(say)) as t:
            self.play(Transform(tk, new_tk), Transform(step, step1),
                      *[d.animate.move_to([w * u1, y, 0]) for d, w in zip(dots, small)],
                      out.animate.move_to([12.7 * u1, y, 0]),
                      out_lab.animate.move_to([12.7 * u1, y + 0.75, 0]), run_time=2.0)
            self.wait(t.duration * 0.2)
            snapped = [0.0, -s1, 0.0, 0.0]
            self.play(*[d.animate.move_to([v * u1, y, 0]) for d, v in zip(dots, snapped)],
                      run_time=1.2)
            self.play(FadeIn(zeros), run_time=0.6)

        ask = text("What would you change?", 40, C_S).move_to([0, 2.0, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(ask), run_time=0.8)
            self.wait(S.PONDER)

        self.clear_stage()
        rows, cols, c = 6, 8, 0.56
        cx, cy = -2.6, -0.25

        def pos(r, col):
            return np.array([cx + (col - (cols - 1) / 2) * c, cy + ((rows - 1) / 2 - r) * c, 0])

        cells = VGroup(*[box(c - 0.08, c - 0.08, C_W, 0.55, 0).move_to(pos(r, k))
                         for r in range(rows) for k in range(cols)])
        bad = cells[1 * cols + 5]
        bad.set_fill(C_ERR, 1.0)

        def outline(r0, r1, k0, k1):
            a, b = pos(r0, k0), pos(r1, k1)
            return box(b[0] - a[0] + c - 0.02, a[1] - b[1] + c - 0.02, C_S, 0, 3.5) \
                .move_to((a + b) / 2)

        def hurt(members):
            """Animate which weights lose resolution because they share the outlier's scale."""
            return [cells[i].animate.set_fill(C_ERR, 1.0 if cells[i] is bad else 0.3)
                    if i in members else cells[i].animate.set_fill(C_W, 0.55)
                    for i in range(rows * cols)]

        def panel(name, desc):
            return VGroup(text(name, 34, C_S), centered(desc, 24)) \
                .arrange(DOWN, buff=0.3).move_to([3.7, 0.0, 0])

        per_t = VGroup(outline(0, rows - 1, 0, cols - 1))
        per_c = VGroup(*[outline(r, r, 0, cols - 1) for r in range(rows)])
        per_b = VGroup(*[outline(r, r, k, k + 3) for r in range(rows) for k in (0, 4)])
        title = heading("who shares a scale?", S.WHITE, 30)
        p1 = panel("per tensor", "1 scale for\nthe whole matrix")
        p2 = panel("per channel", "1 scale per row")
        p3 = panel("per block", "1 scale per small group\n(often 32 to 128 weights)")
        legend = text("red = precision damaged by the outlier", 22, C_ERR).move_to([cx, -2.6, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(title), FadeIn(cells), run_time=0.8)
            self.play(Create(per_t[0]), FadeIn(p1), *hurt(range(rows * cols)), FadeIn(legend),
                      run_time=1.2)
            self.wait(t.duration * 0.2)
            self.play(Transform(per_t, per_c), Transform(p1, p2), *hurt(range(cols, 2 * cols)),
                      run_time=1.3)
            self.wait(t.duration * 0.2)
            self.play(Transform(per_t, per_b), Transform(p1, p3), *hurt(range(cols + 4, 2 * cols)),
                      run_time=1.3)

        cost = VGroup(text("memory for the scales", 24, S.GREY),
                      text("finer groups → more scales", 28, C_ERR)) \
            .arrange(DOWN, buff=0.2).move_to([3.7, -1.9, 0])
        with self.narrate(next(say)) as t:
            self.play(Transform(per_t, per_t.copy()), Indicate(p1[0], color=C_S), run_time=1.0)
            self.wait(t.duration * 0.5)
            self.play(FadeIn(cost), run_time=0.8)


# ── 4. Number formats ────────────────────────────────────────────────────
NF4 = [-1.0, -0.6962, -0.5251, -0.3949, -0.2844, -0.1848, -0.0911, 0.0,
       0.0796, 0.1609, 0.2461, 0.3379, 0.4407, 0.5626, 0.7230, 1.0]
INT4 = [k / 7 for k in range(-7, 8)]
FP4 = sorted({s * v / 6 for s in (-1, 1) for v in (0, 0.5, 1, 1.5, 2, 3, 4, 6)})


def bit_field(name: str, exp: int, man: int, y: float, w_bit: float = 0.27, x0: float = -4.3):
    """Sign / exponent / mantissa boxes, one cell per bit, left aligned at x0."""
    g = VGroup(text(name, 30).move_to([x0 - 0.9, y, 0]))
    x = x0
    for n, color in ((1, S.GREY), (exp, C_S), (man, C_Q)):
        for _ in range(n):
            g.add(box(w_bit - 0.04, 0.5, color, 0.6, 1).move_to([x + w_bit / 2, y, 0]))
            x += w_bit
        x += 0.08
    return g


class S4_Formats(Beats):
    def construct(self):
        say = self.lines()
        half = 5.6

        def scale_line(levels, y, name, color=C_Q):
            return VGroup(text(name, 26, color).move_to([0, y + 0.6, 0]),
                          line_h(-half, half, y),
                          ticks([v * half for v in levels], y, color, 0.45, 3.5))

        head = heading("where do the levels sit?", S.WHITE, 30)
        li = scale_line(INT4, 1.5, "integer (INT4): evenly spaced")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), run_time=0.6)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(li), run_time=1.2)

        lf = scale_line(FP4, -0.4, "floating point (FP4): dense near zero", C_S)

        def bell(y, height=1.0, sigma=0.3):
            return FunctionGraph(lambda x: y + height * np.exp(-(x / half) ** 2 / (2 * sigma ** 2)),
                                 x_range=[-half, half], color=C_W, stroke_width=4)

        curve = bell(-2.9, 1.3)
        curve_lab = text("typical weight values", 24, C_W).move_to([3.9, -2.2, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(lf), run_time=1.2)
            self.wait(t.duration * 0.4)
            self.play(Create(curve), FadeIn(curve_lab), run_time=1.5)

        self.clear_stage()
        h16 = heading("16 bits", S.WHITE, 32)
        f32 = bit_field("FP32", 8, 23, 1.9)
        f16 = bit_field("FP16", 5, 10, 0.65)
        b16 = bit_field("BF16", 8, 7, -0.6)
        key = VGroup(text("sign", 22, S.GREY), text("exponent = range", 22, C_S),
                     text("mantissa = precision", 22, C_Q)).arrange(RIGHT, buff=0.7) \
            .move_to([0, -1.6, 0])
        use16 = use_tag("BF16: training, and the full-quality reference")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(h16), FadeIn(f32), FadeIn(key), run_time=1.0)
            self.play(FadeIn(f16), run_time=0.8)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(b16), run_time=0.8)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(use16, shift=UP * 0.2), run_time=0.8)

        self.clear_stage()
        h8 = heading("8 bits: FP8", S.WHITE, 32)
        e4 = bit_field("E4M3", 4, 3, 1.3, 0.5, -3.6)
        e5 = bit_field("E5M2", 5, 2, -0.4, 0.5, -3.6)
        m4 = text("largest value 448", 28, C_Q).move_to([3.4, 1.3, 0])
        m5 = text("largest value 57,344", 28, C_S).move_to([3.4, -0.4, 0])
        use8 = use_tag("E4M3: weights and activations   ·   E5M2: often gradients")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(h8), FadeIn(e4), FadeIn(e5), run_time=1.0)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(m4), run_time=0.7)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(m5), run_time=0.7)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(use8, shift=UP * 0.2), run_time=0.8)

        self.clear_stage()
        h4 = heading("4 bits: only 16 codes", S.WHITE, 32)
        a = scale_line(INT4, 1.7, "INT4")
        b = scale_line(FP4, 0.2, "FP4", C_S)
        c = scale_line(NF4, -1.3, "NF4 (NormalFloat)", C_USE)
        curve = bell(-3.4, 1.2)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(h4), FadeIn(a), FadeIn(b), run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(c), run_time=1.0)
            self.play(Create(curve), run_time=1.5)


# ── 5. What gets quantized ───────────────────────────────────────────────
class S5_What(Beats):
    def construct(self):
        say = self.lines()
        head = heading("what do you shrink?", S.WHITE, 32)
        w = card("weights\n(the model)", C_W, 3.2, 1.5, 28).move_to([-4.4, 0.7, 0])
        math = card("matrix\nmultiply", S.GREY, 2.6, 1.5, 28).move_to([0, 0.7, 0])
        act = card("activations\n(made while running)", C_ACT, 3.4, 1.5, 26).move_to([4.5, 0.7, 0])
        kv = card("KV cache (memory of the conversation)", C_ACT, 6.4, 0.9, 26) \
            .move_to([0, -1.5, 0])
        a1 = Arrow(w.get_right(), math.get_left(), buff=0.08, color=S.GREY)
        a2 = Arrow(math.get_right(), act.get_left(), buff=0.08, color=S.GREY)
        a3 = DoubleArrow(math.get_bottom(), kv.get_top(), buff=0.08, color=S.GREY,
                         tip_length=0.2)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(w), run_time=0.8)
            self.wait(t.duration * 0.2)
            self.play(GrowArrow(a1), FadeIn(math), GrowArrow(a2), FadeIn(act), run_time=1.2)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(a3), FadeIn(kv), run_time=1.0)

        def bits(s, color, mob):
            return text(s, 30, color, weight="BOLD").next_to(mob, UP, buff=0.2)

        bw, bm = bits("4 bit", C_Q, w), bits("16 bit", S.WHITE, math)
        name = text("W4A16: 4-bit Weights, 16-bit Activations", 30, C_S).move_to([0, -2.6, 0])
        use = use_tag("saves memory, and usually speeds up token-by-token writing")
        with self.narrate(next(say)) as t:
            self.play(FadeOut(kv), FadeOut(a3), run_time=0.5)
            self.play(FadeIn(bw), FadeIn(bm), FadeIn(name), run_time=1.0)
            self.wait(t.duration * 0.35)
            self.play(FadeIn(use, shift=UP * 0.2), run_time=0.8)

        bw8, bm8, ba8 = bits("8 bit", C_Q, w), bits("8 bit", C_Q, math), bits("8 bit", C_Q, act)
        name8 = text("W8A8: 8-bit Weights, 8-bit Activations", 30, C_S).move_to(name)
        use2 = use_tag("faster math: higher throughput for long prompts and big batches")
        with self.narrate(next(say)) as t:
            self.play(Transform(bw, bw8), Transform(bm, bm8), FadeIn(ba8), Transform(name, name8),
                      run_time=1.2)
            self.wait(t.duration * 0.35)
            self.play(FadeOut(use), FadeIn(use2), run_time=0.8)


# ── 6. Making 8-bit work ─────────────────────────────────────────────────
class S6_EightBit(Beats):
    def construct(self):
        say = self.lines()
        rows, cols, c = 5, 10, 0.6
        hot = (3, 7)
        head = heading("activations: outliers in the same channels", S.WHITE, 30)

        def col_group(k):
            color, op = (C_ERR, 0.95) if k in hot else (C_ACT, 0.45)
            return VGroup(*[box(c - 0.08, c - 0.08, color, op, 0)
                            .move_to([(k - (cols - 1) / 2) * c, 0.5 - (r - 2) * c, 0])
                            for r in range(rows)])

        grid = VGroup(*[col_group(k) for k in range(cols)])
        cl = text("each column is a channel, each row a token", 22, S.GREY).move_to([0, -1.6, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(g) for g in grid], lag_ratio=0.1), FadeIn(cl),
                      run_time=2.0)

        outl = VGroup(*[grid[k] for k in hot])
        rest = VGroup(*[grid[k] for k in range(cols) if k not in hot])
        name = text("LLM.int8()", 34, C_S).move_to([0, 2.4, 0])
        lab16 = text("2 outlier channels → 16-bit multiply", 26, C_ERR).move_to([3.6, -1.6, 0])
        lab8 = text("all the rest → 8-bit multiply", 26, C_Q).move_to([-3.4, -1.6, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeOut(cl), FadeIn(name), run_time=0.6)
            self.play(rest.animate.arrange(RIGHT, buff=0.08).move_to([-3.0, 0.5, 0]),
                      outl.animate.arrange(RIGHT, buff=0.08).move_to([3.6, 0.5, 0]), run_time=1.5)
            self.play(FadeIn(lab8), FadeIn(lab16), run_time=0.8)
            self.wait(t.duration * 0.25)
            frac = text("in real models, over 99.9% of values stay in 8 bits", 24, S.GREY) \
                .move_to([0, -2.7, 0])
            self.play(FadeIn(frac), run_time=0.6)

        self.clear_stage()
        name = text("SmoothQuant", 34, C_S).to_edge(UP, buff=S.EDGE_BUFF)
        xs = [-1.3, 0.9, 3.1]

        def row(vals, y, color, hi=None):
            return VGroup(*[card(v, C_ERR if i == hi else color, 1.7, 0.85, 30)
                            .move_to([x, y, 0]) for i, (x, v) in enumerate(zip(xs, vals))])

        al = text("activations x", 26, C_ACT).move_to([-4.4, 1.3, 0])
        wl = text("weights w", 26, C_W).move_to([-4.4, -0.1, 0])
        x = row(["0.8", "50", "-1.1"], 1.3, C_ACT, hi=1)
        w = row(["0.5", "0.2", "-0.7"], -0.1, C_W)
        total = text("sum of x × w = 11.17", 32).move_to([0.9, -1.5, 0])
        div = text("÷ 10", 28, C_S).move_to([0.9, 2.2, 0])
        mul = text("× 10", 28, C_S).move_to([0.9, -0.9, 0])
        x2 = row(["0.8", "5", "-1.1"], 1.3, C_ACT)
        w2 = row(["0.5", "2.0", "-0.7"], -0.1, C_W)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(name), FadeIn(al), FadeIn(wl), FadeIn(x), FadeIn(w), FadeIn(total),
                      run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(total.animate.shift(DOWN * 0.5), FadeIn(div), run_time=0.7)
            self.play(Transform(x, x2), run_time=1.0)
            self.play(FadeIn(mul), Transform(w, w2), run_time=1.0)
            self.wait(t.duration * 0.15)
            self.play(Indicate(total, color=C_USE, scale_factor=1.2), run_time=1.2)

        use = use_tag("LLM.int8(), SmoothQuant or FP8:\nserving many users, very little quality loss")
        with self.narrate(next(say)) as t:
            self.play(FadeOut(total), FadeIn(use, shift=UP * 0.2), run_time=0.8)


# ── 7. Smarter 4-bit ─────────────────────────────────────────────────────
class S7_FourBit(Beats):
    def construct(self):
        say = self.lines()
        head = heading("4 bits: round with care", S.WHITE, 32)
        xs = [-2.0, 0.6]

        def row(vals, y, color):
            return VGroup(*[card(v, color, 1.9, 0.85, 30).move_to([x, y, 0])
                            for x, v in zip(xs, vals)])

        wl = text("weights", 26, C_W).move_to([-4.8, 1.5, 0])
        ql = text("rounded", 26, C_Q).move_to([-4.8, 0.1, 0])
        ins = text("both inputs are 1; the only levels are whole numbers", 24, S.GREY) \
            .move_to([0, -2.4, 0])
        w = row(["0.4", "0.4"], 1.5, C_W)
        q = row(["0", "0"], 0.1, C_Q)
        out_w = text("true output 0.8", 30, C_W).move_to([4.1, 1.5, 0])
        out_q = text("output 0", 34, C_ERR).move_to([4.1, 0.1, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(wl), FadeIn(w), FadeIn(ins), run_time=1.0)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(ql), *[TransformFromCopy(a, b) for a, b in zip(w, q)], run_time=1.2)
            self.play(FadeIn(out_w), run_time=0.6)
            self.wait(t.duration * 0.1)
            self.play(FadeIn(out_q), run_time=0.6)

        name = text("GPTQ: push the error forward", 30, C_S).move_to([0, 2.7, 0])
        carried = card("0.8", C_ERR, 1.9, 0.85, 30).move_to(w[1])
        one = card("1", C_Q, 1.9, 0.85, 30).move_to(q[1])
        out_g = text("output 1", 34, C_USE).move_to(out_q)
        arrow = CurvedArrow(q[0].get_bottom() + DOWN * 0.1, q[1].get_bottom() + DOWN * 0.1,
                            angle=PI / 3, color=C_ERR)
        lost = text("lost 0.4", 24, C_ERR).move_to([-0.7, -1.35, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(name), FadeOut(out_q), FadeOut(q[1]), run_time=0.8)
            self.wait(t.duration * 0.3)
            self.play(Create(arrow), FadeIn(lost), run_time=1.0)
            self.play(Transform(w[1], carried), run_time=1.0)
            self.play(FadeIn(one), run_time=0.8)
            self.play(FadeIn(out_g), run_time=0.8)

        self.clear_stage(keep=(head,))
        name = text("AWQ: protect the weights that matter", 30, C_S).move_to([0, 2.5, 0])
        al = text("how large the incoming activations are", 24, C_ACT).move_to([-3.4, 1.6, 0])
        hs = [0.35, 0.3, 1.9, 0.4, 0.25, 0.35]
        bars = VGroup(*[box(0.55, h, C_ERR if h > 1 else C_ACT, 0.8, 0)
                        .move_to([-5.15 + i * 0.7, -0.9, 0], aligned_edge=DOWN)
                        for i, h in enumerate(hs)])
        cl = text("channels", 22, S.GREY).move_to([-3.4, -1.35, 0])
        steps = VGroup(text("important weight:  0.4", 28, C_W),
                       text("round now:  0  (lost)", 28, C_ERR),
                       text("scale up × 4:  1.6", 28, C_S),
                       text("round:  2", 28, C_Q),
                       text("undo the scale:  2 ÷ 4 = 0.5", 28, C_USE)) \
            .arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([3.2, 0.2, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(name), FadeIn(al), FadeIn(bars), FadeIn(cl), run_time=1.0)
            self.wait(t.duration * 0.25)
            for s in steps:
                self.play(FadeIn(s, shift=UP * 0.15), run_time=0.5)
                self.wait(t.duration * 0.07)

        use = use_tag("GPTQ and AWQ: fit a big model on one GPU\n(4-bit weights, no retraining)")
        with self.narrate(next(say)) as t:
            self.wait(t.duration * 0.35)
            self.play(FadeIn(use, shift=UP * 0.2), run_time=0.8)


# ── 8. Local: GGUF ───────────────────────────────────────────────────────
class S8_Local(Beats):
    def construct(self):
        say = self.lines()
        head = heading("GGUF: the llama.cpp file format", S.WHITE, 32)
        parts = VGroup(*[card(s, c, w, 1.2, 56) for s, c, w in
                         (("Q4", C_Q, 2.2), ("_K", C_S, 1.6), ("_M", C_USE, 1.6))]) \
            .arrange(RIGHT, buff=0.1).move_to([0, 1.2, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), run_time=0.8)
            self.wait(t.duration * 0.1)
            self.play(FadeIn(parts), run_time=1.0)

        def explain(s, color, x, part):
            lab = centered(s, 26, color).move_to([x, -1.1, 0])
            arr = Arrow(part.get_bottom(), lab.get_top(), buff=0.12, color=color, stroke_width=3)
            return VGroup(arr, lab)

        e1 = explain("about 4 bits\nper weight", C_Q, -4.2, parts[0])
        e2 = explain("K-quant: scales\nfor small blocks", C_S, 0, parts[1])
        e3 = explain("medium mix: some\nlayers get more bits", C_USE, 4.2, parts[2])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(e1), run_time=0.8)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(e2), run_time=0.8)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(e3), run_time=0.8)

        self.clear_stage(keep=(head,))
        x0, k = -3.6, 0.5

        def bar(label, bpw, gib, color, y):
            b = box(gib * k, 0.6, color, 0.75, 0).move_to([x0, y, 0], aligned_edge=LEFT)
            lab = text(label, 26, color).next_to([x0, y, 0], LEFT, buff=0.3)
            val = text(f"{gib} GiB  ·  {bpw} bits", 22).next_to(b, RIGHT, buff=0.2)
            return VGroup(lab, b, val)

        sub = text("Llama 3.1 8B, sizes from the llama.cpp docs", 24, S.GREY).move_to([0, 2.3, 0])
        b16 = bar("F16", "16.0", 14.96, C_W, 1.2)
        b8 = bar("Q8_0", "8.5", 7.95, C_Q, 0.1)
        b4 = bar("Q4_K_M", "4.9", 4.58, C_USE, -1.0)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(sub), FadeIn(b16), run_time=0.8)
            self.play(FadeIn(b8), run_time=0.8)
            self.wait(t.duration * 0.2)
            self.play(FadeIn(b4), run_time=0.8)

        use = use_tag("GGUF: laptops, CPUs, Macs, consumer GPUs")
        split = VGroup(card("some layers on the GPU", C_Q, 4.0, 0.8, 24),
                       card("the rest in ordinary RAM", S.GREY, 4.0, 0.8, 24)) \
            .arrange(RIGHT, buff=0.15).move_to([0, -2.1, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(use, shift=UP * 0.2), run_time=0.8)
            self.wait(t.duration * 0.35)
            self.play(FadeIn(split), run_time=0.8)


# ── 9. Fine-tuning and QAT ───────────────────────────────────────────────
class S9_Training(Beats):
    def construct(self):
        say = self.lines()
        head = heading("can we train in 4 bits?", C_S, 32)
        y = 0.0
        axis = line_h(-6, 6, y)
        lv = ticks([-4.0, 0.0, 4.0], y, C_Q, 0.6, 4)
        labs = VGroup(*[text(s, 26, C_Q).move_to([x, y - 0.75, 0])
                        for s, x in (("0.000", -4.0), ("0.181", 0.0), ("0.363", 4.0))])
        dot = Dot([0, y, 0], color=C_W, radius=0.14)
        nudge = Arrow([0, 0.8, 0], [0.45, 0.8, 0], buff=0, color=C_ERR,
                      max_tip_length_to_length_ratio=0.4)
        upd = text("update: +0.001  (drawn much too big)", 26, C_ERR).move_to([0, 1.5, 0])
        res = text("round again → 0.181. Nothing changed.", 30, C_ERR).move_to([0, -2.3, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(axis), FadeIn(lv), FadeIn(labs), FadeIn(dot),
                      run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(GrowArrow(nudge), FadeIn(upd), run_time=0.8)
            self.play(dot.animate.shift(RIGHT * 0.45), run_time=0.8)
            self.wait(t.duration * 0.15)
            self.play(dot.animate.shift(LEFT * 0.45), FadeIn(res), run_time=0.8)

        self.clear_stage()
        head = heading("QLoRA", C_S, 36)
        big = card("big model\nfrozen, stored in NF4", C_Q, 4.6, 3.0, 30).move_to([-2.8, 0.2, 0])
        a = card("A", C_USE, 0.7, 2.4, 30).move_to([2.0, 0.2, 0])
        b = card("B", C_USE, 2.4, 0.7, 30).move_to([4.0, 0.2, 0])
        lab = centered("small LoRA matrices\ntrained in higher precision", 26, C_USE) \
            .move_to([3.3, 2.0, 0])
        plus = text("+", 48).move_to([0.55, 0.2, 0])
        use = use_tag("QLoRA: fine-tuning on one GPU (65B model on a 48 GB card)")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(big), run_time=1.0)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(plus), FadeIn(a), FadeIn(b), FadeIn(lab), run_time=1.0)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(use, shift=UP * 0.2), run_time=0.8)

        self.clear_stage()
        head = heading("quantization-aware training (QAT)", C_S, 32)
        full = card("precise copy\nof the weights", C_W, 3.2, 1.3, 26).move_to([-4.3, 0.6, 0])
        rnd = card("pretend\nto round", C_Q, 2.6, 1.3, 26).move_to([0, 0.6, 0])
        fwd = card("run the model,\nmeasure the error", S.GREY, 3.2, 1.3, 26).move_to([4.3, 0.6, 0])
        a1 = Arrow(full.get_right(), rnd.get_left(), buff=0.08, color=S.GREY)
        a2 = Arrow(rnd.get_right(), fwd.get_left(), buff=0.08, color=S.GREY)
        loop = CurvedArrow(fwd.get_bottom() + DOWN * 0.1, full.get_bottom() + DOWN * 0.1,
                           angle=-PI / 4, color=C_ERR)
        up = text("update the precise copy", 24, C_ERR).move_to([0, -2.2, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(full), run_time=0.8)
            self.wait(t.duration * 0.2)
            self.play(GrowArrow(a1), FadeIn(rnd), GrowArrow(a2), FadeIn(fwd), run_time=1.5)
            self.wait(t.duration * 0.15)
            self.play(Create(loop), FadeIn(up), run_time=1.2)

        self.clear_stage(keep=(head,))
        x0, k = -3.4, 0.12

        def bar(label, gb, color, yy):
            bb = box(gb * k, 0.6, color, 0.75, 0).move_to([x0, yy, 0], aligned_edge=LEFT)
            l = text(label, 26, color).next_to([x0, yy, 0], LEFT, buff=0.3)
            v = text(f"{gb} GB", 24).next_to(bb, RIGHT, buff=0.2)
            return VGroup(l, bb, v)

        sub = text("Gemma 3 27B weights (Google's figures)", 26, S.GREY).move_to([0, 2.1, 0])
        g16 = bar("BF16", 54, C_W, 0.8)
        g4 = bar("QAT int4", 14.1, C_USE, -0.4)
        use = use_tag("QAT: the best small model you can get, if a training run is possible")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(sub), FadeIn(g16), run_time=0.8)
            self.wait(t.duration * 0.2)
            self.play(FadeIn(g4), run_time=0.8)
            self.wait(t.duration * 0.35)
            self.play(FadeIn(use, shift=UP * 0.2), run_time=0.8)

        self.clear_stage()
        head = heading("BitNet b1.58: three values", C_S, 32)
        rng = np.random.default_rng(3)
        cells = VGroup(*[card(("-1", "0", "+1")[v], (C_ERR, S.GREY, C_Q)[v], 0.75, 0.6, 24)
                         for v in rng.integers(0, 3, 30)]) \
            .arrange_in_grid(5, 6, buff=0.1).move_to([-2.2, -0.1, 0])
        eq = VGroup(MathTex(r"\log_2 3 \approx 1.58 \text{ bits}", font_size=48, color=S.WHITE),
                    centered("trained this way\nfrom the start", 28)) \
            .arrange(DOWN, buff=0.45).move_to([3.4, 0.0, 0])
        use = use_tag("research direction: very cheap, low-power hardware")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(cells), run_time=1.0)
            self.play(FadeIn(eq), run_time=1.0)
            self.wait(t.duration * 0.5)
            self.play(FadeIn(use, shift=UP * 0.2), run_time=0.8)


# ── 10. Hardware block formats ───────────────────────────────────────────
class S10_Blocks(Beats):
    def construct(self):
        say = self.lines()
        head = heading("block formats built into the chip", S.WHITE, 32)

        def block(n, y, x0=-5.6, w=0.26):
            vals = VGroup(*[box(w - 0.04, 0.55, C_Q, 0.6, 1).move_to([x0 + i * w, y, 0])
                            for i in range(n)])
            sc = card("scale", C_S, 1.2, 0.55, 20, 0.4).next_to(vals, RIGHT, buff=0.25)
            return VGroup(vals, sc)

        mx = block(32, 1.3)
        mxl = text("MXFP4: 32 values share one 8-bit scale", 26, C_Q).move_to([-1.6, 2.1, 0])
        mxm = MathTex(r"4 + \tfrac{8}{32} = 4.25 \text{ bits}", font_size=36, color=S.WHITE) \
            .move_to([-3.4, 0.4, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), run_time=0.6)
            self.play(FadeIn(mxl), FadeIn(mx), run_time=1.2)
            self.wait(t.duration * 0.35)
            self.play(Write(mxm), run_time=1.0)

        nv = block(16, -1.0)
        nvl = text("NVFP4: 16 values share a finer scale", 26, C_Q).move_to([-2.6, -0.3, 0])
        nvm = MathTex(r"4 + \tfrac{8}{16} = 4.5 \text{ bits}", font_size=36, color=S.WHITE) \
            .move_to([-3.4, -1.9, 0])
        oss = centered("gpt-oss: MoE weights in MXFP4\n120B fits one 80 GB GPU\n"
                       "20B runs in 16 GB of memory", 24, S.GREY).move_to([3.1, -1.6, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(nvl), FadeIn(nv), Write(nvm), run_time=1.5)
            self.wait(t.duration * 0.35)
            self.play(FadeIn(oss), run_time=1.0)

        use = use_tag("MXFP4 / NVFP4: recent chips with native 4-bit math")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(use, shift=UP * 0.2), run_time=0.8)


# ── 11. The KV cache ─────────────────────────────────────────────────────
class S11_KVCache(Beats):
    def construct(self):
        say = self.lines()
        head = heading("the KV cache", C_ACT, 34)
        cols = VGroup(*[box(0.22, 2.2, C_ACT, 0.6, 1).move_to([-5.4 + i * 0.26, 0.5, 0])
                        for i in range(42)])
        axis = text("one more column for every token →", 24, S.GREY).move_to([0, -1.1, 0])
        fact = text("70B model, 16-bit: about 0.33 MB per token", 28).move_to([0, -2.1, 0])
        fact2 = text("100,000 tokens ≈ 33 GB, for one user", 30, C_ERR).move_to([0, -2.9, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(axis), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(c) for c in cols], lag_ratio=0.3),
                      run_time=t.duration * 0.45)
            self.play(FadeIn(fact), run_time=0.7)
            self.play(FadeIn(fact2), run_time=0.7)

        self.clear_stage(keep=(head,))

        def grid(x):
            return VGroup(*[box(0.42, 0.42, C_ACT, 0.45, 0)
                            .move_to([x + (k - 2.5) * 0.48, 0.3 - (r - 2) * 0.48, 0])
                            for r in range(5) for k in range(6)])

        keys, vals = grid(-3.3), grid(3.3)
        kl = text("keys: a scale per channel", 26, C_S).move_to([-3.3, 2.1, 0])
        vl = text("values: a scale per token", 26, C_S).move_to([3.3, 2.1, 0])
        kb = VGroup(*[box(0.46, 2.4, C_S, 0, 3).move_to([-3.3 + (k - 2.5) * 0.48, 0.3, 0])
                      for k in range(6)])
        vb = VGroup(*[box(2.88, 0.46, C_S, 0, 3).move_to([3.3, 0.3 - (r - 2) * 0.48, 0])
                      for r in range(5)])
        kivi = text("KIVI: 16 bits → 2 bits", 34, C_Q).move_to([0, -1.8, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(keys), FadeIn(vals), run_time=0.8)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(kivi), run_time=0.8)
            self.play(FadeIn(kl), Create(kb), run_time=1.2)
            self.play(FadeIn(vl), Create(vb), run_time=1.2)

        use = use_tag("KV cache quantization: long context, many users")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(use, shift=UP * 0.2), run_time=0.8)


# ── 12. Payoff ───────────────────────────────────────────────────────────
class S12_Payoff(Beats):
    def construct(self):
        say = self.lines()
        q = text("What are you short of?", 44, C_S)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(q), run_time=1.0)

        data = [("training a model", "BF16, or FP8"),
                ("fine-tuning on one GPU", "QLoRA (NF4)"),
                ("throughput for many users", "FP8 / INT8, MXFP4 / NVFP4"),
                ("fitting a big model on one GPU", "AWQ or GPTQ"),
                ("running on a laptop", "GGUF, e.g. Q4_K_M"),
                ("room for long context", "quantize the KV cache")]
        table = VGroup()
        for i, (need, pick) in enumerate(data):
            y = 1.9 - i * 0.8
            table.add(VGroup(text(need, 28).move_to([-3.2, y, 0]),
                             text(pick, 28, C_Q).move_to([3.2, y, 0]),
                             line_h(-6.2, 6.2, y - 0.4, S.DIM, 1.5)))
        with self.narrate(next(say)) as t:
            self.play(q.animate.scale(0.75).to_edge(UP, buff=S.EDGE_BUFF), run_time=0.8)
            self.play(FadeIn(table[0]), run_time=0.7)
            self.wait(t.duration * 0.35)
            self.play(FadeIn(table[1]), run_time=0.7)

        with self.narrate(next(say)) as t:
            for row in table[2:]:
                self.play(FadeIn(row), run_time=0.6)
                self.wait(t.duration * 0.16)

        warn = use_tag("then test on your own task: math, code, long documents")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(warn, shift=UP * 0.2), run_time=0.8)

        with self.narrate(next(say)) as t:
            self.clear_stage()
            end = VGroup(text("fewer bits", 44, C_Q), text("a smart scale", 44, C_S),
                         text("levels in the right places", 44, C_USE)) \
                .arrange(DOWN, buff=0.55)
            for m in end:
                self.play(FadeIn(m, shift=UP * 0.2), run_time=0.7)
        self.wait(1.5)
