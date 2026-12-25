"""The shoreline problem: why AI chips run out of edge before they run out of math.

Render one:   .venv/bin/manim -ql --media_dir media/shoreline videos/shoreline/scenes.py S4_Shoreline
Render all:   .venv/bin/python -m explainer.build shoreline
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from manim import *  # noqa: E402,F403

from explainer import style as S  # noqa: E402
from explainer.components import ExplainerScene, text  # noqa: E402
from videos.shoreline.narration import NARRATION  # noqa: E402

# ── Colour ledger (see script.md) ────────────────────────────────────────
C_CHIP = S.BLUE       # compute: the processor's area
C_MEM = S.TEAL        # memory: model weights, HBM
C_EDGE = S.YELLOW     # shoreline / bandwidth, the key idea
C_BAD = S.RED         # waiting, heat, limits
C_IO = S.PURPLE       # other links (chip-to-chip, server)
C_GOOD = S.GREEN      # a way out

MM = 0.11             # scene units per millimetre in the top views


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


def note(s: str, color: str = S.GREY, size: int = 18) -> Text:
    return text(s, size, color).to_edge(DOWN, buff=0.3)


def flow(start, end, n: int = 14, color: str = C_MEM, radius: float = 0.06, run_time: float = 2.0):
    """A stream of dots travelling from start to end."""
    dots = [Dot(start, radius=radius, color=color) for _ in range(n)]
    return LaggedStart(*[Succession(FadeIn(d, run_time=0.1),
                                    d.animate(rate_func=linear).move_to(end),
                                    FadeOut(d, run_time=0.1)) for d in dots],
                       lag_ratio=0.12, run_time=run_time)


def hbm_top(h: float = 11 * MM, w: float = 10 * MM, label: str = "HBM", size: int = 18) -> VGroup:
    return card(label, C_MEM, w, h, size, 0.35)


class Beats(ExplainerScene):
    def lines(self):
        return iter(NARRATION[type(self).__name__])

    def clear_stage(self, run_time: float = 0.6):
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)


# ── 1. Hook ──────────────────────────────────────────────────────────────
class S1_Hook(Beats):
    def construct(self):
        say = self.lines()
        chip = card("H100", C_CHIP, 3.0, 3.0, 40).move_to([-3.6, -0.3, 0])
        ops = VGroup(text("1,979 trillion", 54, C_CHIP, weight="BOLD"),
                     text("operations per second (peak, 8-bit)", 24, S.GREY)) \
            .arrange(DOWN, buff=0.2).move_to([2.6, 0.7, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(chip, scale=0.9), run_time=1.0)
            self.play(Write(ops[0]), run_time=1.2)
            self.play(FadeIn(ops[1]), run_time=0.6)

        tok = VGroup(text("≈ 48", 72, C_BAD, weight="BOLD"),
                     text("tokens per second, at most", 24, S.GREY)) \
            .arrange(DOWN, buff=0.2).move_to([2.6, -1.5, 0])
        src = note("70B-parameter model at 8 bits per weight · one user · one H100 SXM (3.35 TB/s)")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(src), run_time=0.6)
            self.wait(t.duration * 0.4)
            words = ["The", "shore", "line", "of", "a", "chip"]
            row = VGroup(*[card(w, S.GREY, 1.0, 0.55, 22) for w in words]) \
                .arrange(RIGHT, buff=0.12).move_to([2.6, -2.75, 0])
            for c in row:
                self.play(FadeIn(c), run_time=0.22)
            self.play(FadeIn(tok, shift=UP * 0.2), run_time=0.8)

        coast = chip[0].copy().set_fill(opacity=0).set_stroke(C_EDGE, width=10)
        q = text("Why does a chip this fast write this slowly?", 34, C_EDGE).to_edge(UP, buff=0.5)
        with self.narrate(next(say)) as t:
            self.play(FadeOut(row), FadeIn(q, shift=DOWN * 0.2), run_time=0.8)
            self.wait(t.duration * 0.25)
            self.play(Create(coast), run_time=1.6)
            self.wait(t.duration * 0.15)
            title = VGroup(text("The Shoreline Problem", 64, C_EDGE, weight="BOLD"),
                           text("memory, HBM, and the edge of a chip", 28, S.WHITE)) \
                .arrange(DOWN, buff=0.35)
            self.clear_stage()
            self.play(FadeIn(title, shift=UP * 0.3), run_time=1.0)


# ── 2. Every token reads the whole model ─────────────────────────────────
class S2_ReadEverything(Beats):
    def construct(self):
        say = self.lines()
        mem = box(3.0, 3.6, C_MEM, 0.12).move_to([-4.3, 0.2, 0])
        cells = VGroup(*[box(0.34, 0.34, C_MEM, 0.7, 0) for _ in range(48)]) \
            .arrange_in_grid(8, 6, buff=0.1).move_to(mem)
        mem_lab = text("memory: 70 GB of weights", 24, C_MEM).next_to(mem, UP, buff=0.2)
        chip = card("arithmetic\nunits", C_CHIP, 2.8, 2.8, 30).move_to([4.3, 0.2, 0])
        chip_lab = text("processor", 24, C_CHIP).next_to(chip, UP, buff=0.2)
        pipe = VGroup(Line([-2.8, 0.45, 0], [2.9, 0.45, 0], color=C_EDGE),
                      Line([-2.8, -0.05, 0], [2.9, -0.05, 0], color=C_EDGE))
        with self.narrate(next(say)) as t:
            self.play(FadeIn(mem), FadeIn(cells), FadeIn(mem_lab), run_time=1.2)
            self.wait(t.duration * 0.35)
            self.play(FadeIn(chip), FadeIn(chip_lab), run_time=1.0)
            self.play(Create(pipe), run_time=1.0)

        counter = text("token 1", 30, S.WHITE).move_to([0, -1.0, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(counter), run_time=0.4)
            a, b = [-2.8, 0.2, 0], [2.9, 0.2, 0]
            self.play(flow(a, b, 30), run_time=t.duration * 0.4)
            nxt = text("token 2", 30, S.WHITE).move_to(counter)
            self.play(Transform(counter, nxt), run_time=0.3)
            self.play(flow(a, b, 30), run_time=t.duration * 0.35)

        self.clear_stage()
        # Timeline bars, to scale: 21 ms of reading against 0.07 ms of math.
        x0, full = -4.0, 9.0
        math_lab = text("math", 28, C_CHIP).move_to([-5.3, 1.2, 0])
        read_lab = text("reading", 28, C_MEM).move_to([-5.3, -0.2, 0])
        math_bar = box(full / 295, 0.6, C_CHIP, 0.9, 0).move_to([x0, 1.2, 0], aligned_edge=LEFT)
        math_eq = MathTex(r"\frac{2 \times 70\text{ billion}}{1{,}979\text{ trillion per s}} \approx 0.07\text{ ms}",
                          font_size=36, color=S.WHITE).move_to([0, 2.7, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(math_lab), FadeIn(read_lab), run_time=0.6)
            self.wait(t.duration * 0.25)
            self.play(Write(math_eq), run_time=2.0)
            math_val = text("0.07 ms", 24, C_CHIP).move_to([x0 + 0.9, 1.2, 0])
            self.play(FadeIn(math_bar), FadeIn(math_val), run_time=0.8)

        read_bar = box(full, 0.6, C_MEM, 0.8, 0).move_to([x0, -0.2, 0], aligned_edge=LEFT)
        read_eq = MathTex(r"\frac{70\text{ GB}}{3.35\text{ TB per s}} \approx 21\text{ ms}",
                          font_size=36, color=S.WHITE).move_to([0, -1.6, 0])
        ratio = text("about 300× longer than the math", 30, C_BAD).move_to([0, -2.9, 0])
        with self.narrate(next(say)) as t:
            self.play(Write(read_eq), run_time=1.5)
            self.play(GrowFromEdge(read_bar, LEFT), run_time=t.duration * 0.3, rate_func=linear)
            self.play(FadeIn(ratio), run_time=0.8)
            self.play(Indicate(math_bar, color=C_BAD, scale_factor=2.0), run_time=1.0)

        self.clear_stage()
        eq = MathTex(r"t_{\text{token}}", r"\;\geq\;", r"{", r"M", r"\over", r"B", r"}",
                     font_size=96)
        eq[3].set_color(C_MEM)
        eq[5].set_color(C_EDGE)
        eq.move_to([0, 0.8, 0])
        key = VGroup(text("M  =  bytes of model to read", 28, C_MEM),
                     text("B  =  memory bandwidth, in bytes per second", 28, C_EDGE)) \
            .arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([0, -1.5, 0])
        with self.narrate(next(say)) as t:
            self.play(Write(eq), run_time=1.8)
            self.play(FadeIn(key), run_time=1.0)

        self.play(FadeOut(key), eq.animate.scale(0.55).to_edge(UP, buff=0.5), run_time=0.8)
        weights = card("one pass over the weights", C_MEM, 6.0, 0.8, 26).move_to([0, 1.0, 0])
        xs = [-4.5, -1.5, 1.5, 4.5]
        users = VGroup(*[card(f"user {i + 1}", C_CHIP, 1.8, 0.7, 22).move_to([x, -0.9, 0])
                         for i, x in enumerate(xs)])
        fans = VGroup(*[Arrow(weights.get_bottom(), u.get_top(), buff=0.08, color=C_MEM,
                              stroke_width=3, max_tip_length_to_length_ratio=0.12) for u in users])
        hist = VGroup(*[card("own history", C_BAD, 1.8, 0.55, 18).next_to(u, DOWN, buff=0.12)
                        for u in users])
        foot = note("Simplified: tricks like speculative decoding can get a few tokens out of one pass",
                    size=20)
        with self.narrate(next(say)) as t:
            self.wait(t.duration * 0.15)
            self.play(FadeIn(weights), *[FadeIn(u) for u in users], run_time=0.8)
            self.play(*[GrowArrow(a) for a in fans], run_time=1.0)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(hist, shift=DOWN * 0.2), run_time=0.8)
            self.play(FadeIn(foot), run_time=0.6)


# ── 3. What HBM is ───────────────────────────────────────────────────────
class S3_HBM(Beats):
    def construct(self):
        say = self.lines()
        eq = VGroup(text("bandwidth", 36, C_EDGE), text("=", 36),
                    text("number of wires", 36, C_MEM), text("×", 36),
                    text("speed per wire", 36, S.WHITE)).arrange(RIGHT, buff=0.3)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(eq), run_time=1.2)

        self.play(eq.animate.scale(0.75).to_edge(UP, buff=S.EDGE_BUFF), run_time=0.7)

        # Side view.
        cx = -2.6
        base = card("base die", S.GREY, 2.8, 0.45, 18).move_to([cx, -1.35, 0])
        slices = VGroup(*[box(2.8, 0.24, C_MEM, 0.35, 2).move_to([cx, -0.95 + i * 0.3, 0])
                          for i in range(8)])
        tsvs = VGroup(*[Line([cx + dx, -1.12, 0], [cx + dx, 1.27, 0], color=C_EDGE, stroke_width=2.5)
                        for dx in np.linspace(-1.1, 1.1, 9)])
        slab = text("DRAM slices", 22, C_MEM).next_to(slices, LEFT, buff=0.35)
        tsv_lab = text("through-silicon vias", 22, C_EDGE).move_to([cx, 1.7, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(base), run_time=0.5)
            for s in slices:
                self.play(FadeIn(s, shift=DOWN * 0.3), run_time=t.duration * 0.05)
            self.play(FadeIn(slab), run_time=0.5)
            self.play(Create(tsvs), FadeIn(tsv_lab), run_time=1.5)

        inter = card("silicon interposer", S.GREY, 10.0, 0.55, 22, 0.1).move_to([0, -1.9, 0])
        proc = card("processor", C_CHIP, 3.6, 0.9, 28, 0.3).move_to([2.5, -1.125, 0])
        wires = VGroup(*[Line([cx + 1.4, -1.45 + k * 0.09, 0], [0.7, -1.45 + k * 0.09, 0],
                              color=C_EDGE, stroke_width=2) for k in range(4)])
        src = note("Side view, not to scale")
        with self.narrate(next(say)) as t:
            self.play(FadeIn(inter), FadeIn(src), run_time=0.8)
            self.play(FadeIn(proc, shift=LEFT * 0.4), run_time=1.0)
            self.play(Create(wires), run_time=1.0)

        spec = VGroup(text("one HBM4 stack", 24, S.GREY),
                      text("2,048 wires × 8 Gb/s", 28, S.WHITE),
                      text("≈ 2 TB/s", 56, C_EDGE, weight="BOLD")) \
            .arrange(DOWN, buff=0.22).move_to([3.6, 1.35, 0])
        cmp_ = text("RTX 5090, whole card: 1.79 TB/s", 22, S.GREY).next_to(spec, DOWN, buff=0.3)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(spec[:2]), run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(spec[2], shift=UP * 0.2), run_time=0.8)
            self.play(flow([cx + 1.4, -1.32, 0], [0.7, -1.32, 0], 24, C_EDGE),
                      run_time=t.duration * 0.25)
            self.play(FadeIn(cmp_), run_time=0.6)

        more = VGroup(*[box(2.8, 0.24, C_MEM, 0.35, 2).move_to([cx, -0.95 + i * 0.3, 0])
                        for i in range(8, 12)])
        gate = Line([0.7, -1.8, 0], [0.7, -0.8, 0], color=C_BAD, stroke_width=8)
        cap = text("8 → 12 slices: 1.5× capacity, same wires", 24, C_BAD).move_to([3.6, -0.2, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeOut(spec), FadeOut(cmp_), FadeOut(tsv_lab), run_time=0.6)
            self.play(Create(gate), run_time=0.7)
            self.play(flow([cx, 1.2, 0], [cx, -1.32, 0], 8, C_EDGE, run_time=1.2))
            self.play(flow([cx + 1.4, -1.32, 0], [0.7, -1.32, 0], 8, C_EDGE, run_time=1.0))
            self.play(LaggedStart(*[FadeIn(s, shift=DOWN * 0.3) for s in more], lag_ratio=0.3),
                      run_time=1.5)
            self.play(FadeIn(cap), run_time=0.8)


# ── 4. The shoreline ─────────────────────────────────────────────────────
class S4_Shoreline(Beats):
    def construct(self):
        say = self.lines()
        W, H = 26 * MM, 33 * MM            # reticle field
        sw, sh = 10 * MM, 11 * MM          # one HBM stack
        gap = 0.08
        die = box(W, H, C_CHIP, 0.2).move_to([0, -0.1, 0])
        die_lab = centered("processor", 26, C_CHIP).move_to(die)
        coast = die.copy().set_fill(opacity=0).set_stroke(C_EDGE, width=9)
        coast_lab = text("shoreline", 34, C_EDGE, weight="BOLD").move_to([0, 2.55, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(die), FadeIn(die_lab), run_time=1.0)
            self.wait(t.duration * 0.2)
            self.play(Create(coast), run_time=2.0)
            self.play(FadeIn(coast_lab), run_time=0.8)

        def column(sign):
            x = sign * (W / 2 + gap + sw / 2)
            return VGroup(*[hbm_top().move_to([x, die.get_y() + (1 - i) * sh, 0]) for i in range(3)])

        left, right = column(-1), column(1)
        far = hbm_top().move_to([right.get_x() + sw + 0.7, die.get_y(), 0]).set_opacity(0.45)
        cross = Cross(far, stroke_color=C_BAD, stroke_width=6)
        short = text("short wires", 22, C_GOOD).move_to([3.4, die.get_y() + 1.2, 0])
        toofar = text("too far", 22, C_BAD).next_to(far, DOWN, buff=0.25)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(right[1], shift=LEFT * 0.5), FadeIn(short), run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(far), run_time=0.7)
            self.play(Create(cross), FadeIn(toofar), run_time=0.9)

        dim_w = DoubleArrow(die.get_corner(DL), die.get_corner(DR), buff=0, color=S.WHITE,
                            stroke_width=2, tip_length=0.15).shift(DOWN * 0.3)
        w_lab = text("26 mm", 22).next_to(dim_w, DOWN, buff=0.1)
        lim = VGroup(text("largest printable die", 24, S.GREY),
                     text("26 × 33 mm = 858 mm²", 28, S.WHITE),
                     centered("one HBM stack:\nabout 11 mm wide", 24, C_MEM)) \
            .arrange(DOWN, buff=0.25).move_to([-4.95, 0.3, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeOut(far), FadeOut(cross), FadeOut(toofar), FadeOut(short),
                      FadeOut(right[1]), FadeOut(die_lab), run_time=0.7)
            self.play(FadeIn(lim[:2]), GrowFromCenter(dim_w), FadeIn(w_lab), run_time=1.0)
            self.wait(t.duration * 0.4)
            self.play(FadeIn(lim[2]), run_time=0.8)

        count = text("3 + 3 = 6 stacks", 34, C_MEM).move_to([4.6, 0.6, 0])
        io_lab = text("links to other chips and the server", 22, C_IO).move_to([0, -3.3, 0])
        io_top = Line(die.get_corner(UL), die.get_corner(UR), color=C_IO, stroke_width=9)
        io_bot = Line(die.get_corner(DL), die.get_corner(DR), color=C_IO, stroke_width=9)
        with self.narrate(next(say)) as t:
            self.play(FadeOut(dim_w), FadeOut(w_lab), run_time=0.4)
            for c in left:
                self.play(FadeIn(c, shift=RIGHT * 0.4), run_time=0.4)
            for c in right:
                self.play(FadeIn(c, shift=LEFT * 0.4), run_time=0.4)
            self.play(FadeIn(count), run_time=0.6)
            self.wait(t.duration * 0.1)
            self.play(Create(io_top), Create(io_bot), FadeIn(io_lab), run_time=1.2)

        h100 = VGroup(text("H100 die: 814 mm²", 28, C_CHIP),
                      text("6 HBM sites, 5 active", 28, C_MEM)) \
            .arrange(DOWN, buff=0.25).move_to([4.6, 0.3, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeOut(count), FadeIn(h100), run_time=0.8)
            self.wait(t.duration * 0.45)
            off = right[2]
            self.play(off[0].animate.set_fill(opacity=0.05).set_stroke(S.GREY),
                      off[1].animate.set_opacity(0.25), run_time=1.0)

        ask = text("The coast is full. How do we get more bandwidth?", 32, C_EDGE) \
            .to_edge(UP, buff=S.EDGE_BUFF)
        with self.narrate(next(say)) as t:
            self.play(FadeOut(coast_lab), FadeOut(lim), FadeOut(h100), FadeIn(ask), run_time=0.8)
            self.play(Indicate(coast, color=C_EDGE, scale_factor=1.04), run_time=1.2)
            self.wait(S.PONDER)


# ── 5. Area grows faster than edge ───────────────────────────────────────
class S5_AreaVsEdge(Beats):
    def construct(self):
        say = self.lines()
        head = VGroup(text("compute ∝ area", 36, C_CHIP), text("bandwidth ∝ edge", 36, C_EDGE)) \
            .arrange(RIGHT, buff=1.5).to_edge(UP, buff=S.EDGE_BUFF)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head[0]), run_time=1.0)
            demo = box(1.6, 1.6, C_CHIP, 0.25, 0).move_to([-3.6, 0, 0])
            self.play(FadeIn(demo), run_time=0.8)
            self.wait(t.duration * 0.2)
            rim = demo.copy().set_fill(opacity=0).set_stroke(C_EDGE, width=8)
            self.play(FadeIn(head[1]), Create(rim), run_time=1.2)

        def square(side, x):
            r = box(side, side, C_CHIP, 0.25)
            r.set_stroke(C_EDGE, width=8)
            return r.move_to([x, 0, 0])

        small, big = square(1.6, -3.6), square(3.2, 2.6)
        s_lab = VGroup(text("area 1", 24, C_CHIP), text("edge 4", 24, C_EDGE)) \
            .arrange(DOWN, buff=0.15).next_to(small, DOWN, buff=0.3)
        b_lab = VGroup(text("area 4", 24, C_CHIP), text("edge 8", 24, C_EDGE)) \
            .arrange(DOWN, buff=0.15).next_to(big, DOWN, buff=0.3)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(small), FadeIn(s_lab), run_time=0.8)
            self.remove(demo, rim)
            grow = small.copy()
            self.play(Transform(grow, big), run_time=2.0)
            self.play(FadeIn(b_lab), run_time=0.8)

        tiles = VGroup(*[box(0.3, 0.3, C_CHIP, 0.85, 0) for _ in range(64)]) \
            .arrange_in_grid(8, 8, buff=0.08).move_to(grow)
        fine = VGroup(*[box(0.14, 0.14, C_CHIP, 0.95, 0) for _ in range(256)]) \
            .arrange_in_grid(16, 16, buff=0.05).move_to(grow)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(tiles), run_time=0.8)
            self.wait(t.duration * 0.2)
            self.play(Transform(tiles, fine), run_time=1.5)
            self.play(Indicate(grow, color=C_EDGE, scale_factor=1.03), run_time=1.0)

        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
        k = MM * 0.8
        W, H, cy = 33 * k, 26 * k, 0.45

        def die(x, y):
            r = box(W, H, C_CHIP, 0.25, 0).move_to([x, y, 0])
            edges = VGroup(*[Line(r.get_corner(a), r.get_corner(b), color=C_EDGE, stroke_width=8)
                             for a, b in ((UL, UR), (UR, DR), (DR, DL), (DL, UL))])
            return VGroup(r, edges)

        a, b = die(-2.4, cy), die(2.4, cy)
        stat = text("2 separate dies: 236 mm of edge", 28, S.WHITE).move_to([0, -2.4, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(a), FadeIn(b), FadeIn(stat), run_time=1.0)
            self.wait(t.duration * 0.15)
            self.play(a.animate.move_to([0, cy + H / 2, 0]), b.animate.move_to([0, cy - H / 2, 0]),
                      run_time=1.5)
            stat2 = text("joined: 170 mm of edge", 28, S.WHITE).move_to(stat)
            gain = text("2× the area, 1.44× the shoreline", 32, C_EDGE).move_to([0, -3.15, 0])
            seam = DashedLine(a[0].get_corner(DL), a[0].get_corner(DR), color=C_BAD, stroke_width=5)
            self.play(a[1][2].animate.set_color(C_BAD), b[1][0].animate.set_color(C_BAD), run_time=0.6)
            self.play(FadeOut(a[1][2]), FadeOut(b[1][0]), FadeIn(seam), Transform(stat, stat2),
                      run_time=1.0)
            self.play(FadeIn(gain), run_time=0.8)

        sw, sh = 10 * k, 11 * k
        stacks = VGroup()
        for sign in (-1, 1):
            x = sign * (W / 2 + 0.08 + sw / 2)
            stacks.add(*[hbm_top(sh, sw, "HBM", 16).move_to([x, cy + (1.5 - i) * sh, 0])
                         for i in range(4)])
        side = VGroup(text("52 mm side:", 24, S.GREY), text("4 stacks", 28, C_MEM)) \
            .arrange(DOWN, buff=0.2).move_to([-4.6, cy, 0])
        bw = VGroup(text("Blackwell (B200)", 26, C_CHIP), text("8 × HBM3E", 26, C_MEM),
                    text("≈ 8 TB/s", 34, C_EDGE, weight="BOLD")) \
            .arrange(DOWN, buff=0.2).move_to([4.6, cy, 0])
        compare = text("8 stacks, not 6 + 6 = 12", 30, C_BAD).move_to([0, -2.45, 0])
        sketch = note("Simplified sketch with full-size 26 × 33 mm dies")
        with self.narrate(next(say)) as t:
            self.play(FadeOut(stat), FadeOut(gain), FadeIn(sketch), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(s) for s in stacks], lag_ratio=0.15), run_time=2.0)
            self.play(FadeIn(side), FadeIn(bw), run_time=1.0)
            self.wait(t.duration * 0.2)
            self.play(FadeIn(compare), run_time=0.8)

        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
        eq = MathTex(r"B", r"=", r"L", r"\times", r"d", font_size=110)
        eq[0].set_color(C_EDGE)
        eq[2].set_color(C_EDGE)
        eq[4].set_color(C_GOOD)
        eq.move_to([0, 1.4, 0])
        key = VGroup(text("B  =  memory bandwidth", 28, C_EDGE),
                     text("L  =  millimeters of shoreline given to memory", 28, C_EDGE),
                     text("d  =  bytes per second through each millimeter", 28, C_GOOD)) \
            .arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([0, -0.7, 0])
        eg = text("HBM3E: about 1.2 TB/s per stack ÷ 11 mm ≈ 0.11 TB/s per mm", 22, S.GREY) \
            .move_to([0, -2.6, 0])
        with self.narrate(next(say)) as t:
            self.play(Write(eq), run_time=1.5)
            self.play(FadeIn(key), FadeIn(eg), run_time=1.0)
            self.wait(t.duration * 0.45)
            self.play(Indicate(eq[4], color=C_GOOD, scale_factor=1.5), run_time=1.2)


# ── 6. More per millimeter ───────────────────────────────────────────────
class S6_PerMillimeter(Beats):
    def construct(self):
        say = self.lines()
        head = heading("1 · more through every millimeter", C_GOOD)

        def bundle(n, x):
            ys = np.linspace(-1.1, 1.1, n)
            return VGroup(*[Line([x - 1.6, y, 0], [x + 1.6, y, 0], color=C_EDGE, stroke_width=2.5)
                            for y in ys])

        old, new = bundle(12, -3.3), bundle(24, 3.3)
        o_lab = VGroup(text("HBM3E", 28, C_MEM), text("1,024 wires", 26)) \
            .arrange(DOWN, buff=0.15).move_to([-3.3, -2.1, 0])
        n_lab = VGroup(text("HBM4", 28, C_MEM), text("2,048 wires", 26)) \
            .arrange(DOWN, buff=0.15).move_to([3.3, -2.1, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), run_time=0.6)
            self.play(Create(old), FadeIn(o_lab), run_time=1.2)
            self.wait(t.duration * 0.25)
            self.play(Create(new), FadeIn(n_lab), run_time=1.5)

        self.play(*[FadeOut(m) for m in (old, new, o_lab, n_lab)], run_time=0.6)

        proc = box(4.6, 3.2, C_CHIP, 0.15).move_to([2.9, -0.3, 0])
        proc_lab = text("processor", 26, C_CHIP).move_to([3.6, -0.3, 0])
        phy = card("memory\ninterface", C_BAD, 1.3, 2.8, 20, 0.35).move_to([1.35, -0.3, 0])
        dram = VGroup(*[box(2.6, 0.4, C_MEM, 0.35).move_to([-3.8, 1.0 - i * 0.48, 0])
                        for i in range(4)])
        dram_lab = text("DRAM stack", 24, C_MEM).next_to(dram, UP, buff=0.2)
        logic = card("plain base die", S.GREY, 2.6, 0.9, 20).move_to([-3.8, -1.4, 0])
        wide = VGroup(*[Line([-2.5, y, 0], [0.7, y, 0], color=C_EDGE, stroke_width=2)
                        for y in np.linspace(-2.1, -0.7, 14)])
        wide_lab = text("very wide", 22, C_EDGE).move_to([-0.9, -0.35, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(proc), FadeIn(proc_lab), FadeIn(phy), FadeIn(dram),
                      FadeIn(dram_lab), FadeIn(logic), Create(wide), FadeIn(wide_lab), run_time=1.2)
            self.wait(t.duration * 0.2)
            custom = card("custom base die\n+ memory controller", C_GOOD, 2.6, 0.9, 20).move_to(logic)
            self.play(Transform(logic, custom), run_time=1.0)
            self.wait(t.duration * 0.2)
            slim = card("link", C_GOOD, 0.55, 2.8, 20, 0.35).move_to([0.98, -0.3, 0])
            narrow = VGroup(*[Line([-2.5, y, 0], [0.7, y, 0], color=C_EDGE, stroke_width=4)
                              for y in np.linspace(-1.55, -1.25, 3)])
            n2 = text("narrow and fast", 22, C_EDGE).move_to(wide_lab)
            self.play(FadeOut(phy), FadeIn(slim), Transform(wide, narrow), Transform(wide_lab, n2),
                      run_time=1.5)
            self.play(flow([-2.5, -1.4, 0], [0.7, -1.4, 0], 16, C_EDGE, run_time=1.5))

        freed = card("room\nfreed", C_GOOD, 0.7, 2.8, 18, 0.15).move_to([1.7, -0.3, 0])
        claim = text("Marvell's claims: up to 25% more compute area, up to 70% less interface power",
                     22, S.GREY).move_to([0, -3.1, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(freed), run_time=1.0)
            self.play(FadeIn(claim), run_time=0.8)


# ── 7. Go up ─────────────────────────────────────────────────────────────
class S7_GoUp(Beats):
    def construct(self):
        say = self.lines()
        head = heading("2 · go up", C_GOOD)
        chip = card("processor", C_CHIP, 4.6, 0.8, 26, 0.3).move_to([-2.6, -1.6, 0])

        def stack(x, y, w=1.5):
            return VGroup(*[box(w, 0.2, C_MEM, 0.4, 2).move_to([x, y + i * 0.25, 0])
                            for i in range(6)])

        side = VGroup(stack(-6.0, -1.85), stack(0.8, -1.85))
        top = VGroup(stack(-3.75, -0.95, 2.2), stack(-1.45, -0.95, 2.2))
        links = VGroup(*[Line([x, -1.2, 0], [x, -0.95, 0], color=C_EDGE, stroke_width=3)
                         for x in np.linspace(-4.4, -0.8, 19)])
        beside = text("memory beside: connect along the edge", 24, S.GREY).move_to([-2.6, 1.3, 0])
        above = text("memory on top: connect over the whole area", 24, C_EDGE).move_to(beside)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(chip), FadeIn(side), FadeIn(beside), run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(Transform(side[0], top[0]), Transform(side[1], top[1]),
                      Transform(beside, above), run_time=1.8)
            self.play(Create(links), run_time=1.0)

        def reading(label, value, color, y):
            return VGroup(text(label, 22, S.GREY), text(value, 40, color, weight="BOLD")) \
                .arrange(DOWN, buff=0.12).move_to([4.2, y, 0])

        r1 = reading("memory beside, peak", "69 °C", C_GOOD, 1.6)
        r2 = reading("stacked on top, peak", "142 °C", C_BAD, 0.1)
        src = note("imec simulation study, presented at IEDM 2025: four 12-high HBM stacks on a GPU")
        hot = chip[0].copy().set_fill(C_BAD, 0.7).set_stroke(C_BAD)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(r1), FadeIn(src), run_time=0.8)
            self.wait(t.duration * 0.4)
            self.play(FadeIn(hot), run_time=1.5)
            self.bring_to_front(chip[1])
            self.play(FadeIn(r2, shift=UP * 0.2), run_time=0.8)

        r3 = reading("after mitigations", "71 °C", C_EDGE, -1.4)
        cost = text("half the GPU clock → 28% less performance", 24, C_BAD).move_to([-2.6, -2.7, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeOut(hot), FadeIn(r3), run_time=1.2)
            self.wait(t.duration * 0.35)
            self.play(FadeIn(cost), run_time=0.8)


# ── 8. Light, or stay on the chip ────────────────────────────────────────
class S8_Elsewhere(Beats):
    def construct(self):
        say = self.lines()
        head = heading("3 · use light, or never leave the chip", C_GOOD)
        chip = card("processor", C_CHIP, 2.4, 2.6, 26, 0.25).move_to([-3.8, 0, 0])
        optic = card("optical\nengine", C_IO, 1.0, 1.6, 18, 0.35).next_to(chip, RIGHT, buff=0.08)
        far_mem = card("memory,\nfarther away", C_MEM, 2.4, 1.8, 22, 0.25).move_to([4.6, 0, 0])
        fibres = VGroup(*[
            CubicBezier(optic.get_right() + UP * dy, [0, dy * 2 + 0.7, 0], [1.0, dy * 2 - 0.7, 0],
                        far_mem.get_left() + UP * dy).set_stroke(C_EDGE, 3)
            for dy in (-0.45, -0.15, 0.15, 0.45)])
        price = text("cost: converting electricity to light and back", 24, C_BAD).move_to([0, -2.6, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(chip), run_time=0.8)
            self.play(FadeIn(optic), Create(fibres), run_time=1.5)
            self.wait(t.duration * 0.2)
            self.play(FadeIn(far_mem), run_time=1.0)
            self.play(*[MoveAlongPath(Dot(color=C_EDGE, radius=0.07), f) for f in fibres],
                      run_time=1.8)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(price), run_time=0.8)

        self.play(*[FadeOut(m) for m in self.mobjects if m is not head], run_time=0.6)
        wafer = Circle(radius=2.45, color=S.GREY, stroke_width=2).move_to([-3.0, -0.45, 0])
        big = box(3.3, 3.3, C_CHIP, 0.12).move_to(wafer)
        srams = VGroup(*[box(0.2, 0.2, C_MEM, 0.85, 0) for _ in range(100)]) \
            .arrange_in_grid(10, 10, buff=0.11).move_to(wafer)
        facts = VGroup(text("Cerebras WSE-3", 30, C_CHIP),
                       text("44 GB of on-chip SRAM", 28, C_MEM),
                       text("21 PB/s (vendor rating)", 28, C_EDGE),
                       text("= 21,000 TB/s", 24, S.GREY)) \
            .arrange(DOWN, buff=0.25).move_to([3.4, 0.4, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(wafer), FadeIn(big), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(s) for s in srams], lag_ratio=0.01), run_time=1.5)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(facts), run_time=1.2)

        fit = centered("our 70 GB model\ndoesn't fit in 44 GB", 30, C_BAD).move_to([3.4, -2.3, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(fit, shift=UP * 0.2), run_time=1.0)
            self.play(Indicate(srams, color=C_BAD, scale_factor=1.04), run_time=1.2)


# ── 9. Payoff ────────────────────────────────────────────────────────────
class S9_Payoff(Beats):
    def construct(self):
        say = self.lines()
        q = centered("Why does a chip doing 2 quadrillion operations a second\n"
                     "write only about 48 tokens a second?", 32, C_EDGE).to_edge(UP, buff=0.5)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(q), run_time=1.2)

        chip = card("math", C_CHIP, 2.6, 2.6, 36, 0.3).move_to([0, -0.7, 0])
        coast = chip[0].copy().set_fill(opacity=0).set_stroke(C_EDGE, width=9)
        model = card("the whole\nmodel", C_MEM, 2.2, 1.6, 26).move_to([-5.2, -0.7, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(chip), Create(coast), FadeIn(model), run_time=1.2)
            self.play(flow(model.get_right(), chip.get_left(), 28), run_time=t.duration * 0.6)

        eq1 = MathTex(r"t_{\text{token}}", r"\geq", r"{", r"M", r"\over", r"B", r"}", font_size=72)
        eq1[3].set_color(C_MEM)
        eq1[5].set_color(C_EDGE)
        eq1.move_to([-3.5, 0.8, 0])
        eq2 = MathTex(r"B", r"=", r"L", r"\times", r"d", font_size=72)
        eq2[0].set_color(C_EDGE)
        eq2[2].set_color(C_EDGE)
        eq2[4].set_color(C_GOOD)
        eq2.move_to([3.3, 0.8, 0])
        moves = [text("smaller M: fewer bytes per weight", 26, C_MEM).move_to([-3.5, -1.0, 0]),
                 text("bigger d: faster links, optics", 26, C_GOOD).move_to([3.3, -1.0, 0]),
                 text("bigger L: fold into 3D", 26, C_EDGE).move_to([3.3, -1.8, 0])]
        with self.narrate(next(say)) as t:
            self.play(FadeOut(chip), FadeOut(coast), FadeOut(model), run_time=0.5)
            self.play(FadeIn(eq1), FadeIn(eq2), run_time=1.0)
            self.wait(t.duration * 0.1)
            for m in moves:
                self.play(FadeIn(m, shift=UP * 0.2), run_time=0.6)
                self.wait(t.duration * 0.15)

        with self.narrate(next(say)) as t:
            self.clear_stage()
            chip = box(2.8, 2.8, C_CHIP, 0.3).move_to([0, 0.5, 0])
            coast = chip.copy().set_fill(opacity=0).set_stroke(C_EDGE, width=10)
            name = text("The Shoreline Problem", 48, C_EDGE, weight="BOLD").move_to([0, -2.0, 0])
            self.play(FadeIn(chip), run_time=0.8)
            self.play(Create(coast), run_time=1.6)
            self.play(FadeIn(name), run_time=0.8)
        self.wait(1.5)
