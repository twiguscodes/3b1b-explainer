"""Harness² explainer, all scenes.

Render one:   .venv/bin/manim -ql --media_dir media/harness2 videos/harness2/scenes.py S3_Naive
Render all:   .venv/bin/python -m explainer.build harness2
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from manim import *  # noqa: E402,F403

from explainer import style as S  # noqa: E402
from explainer.components import ExplainerScene, text  # noqa: E402
from videos.harness2.narration import NARRATION  # noqa: E402

# ── Colour ledger (see script.md) ────────────────────────────────────────
C_MODEL = S.BLUE      # frozen model weights
C_HARN = S.TEAL       # the execution harness
C_INV = S.PURPLE      # "how the agent works" edit
C_DOM = S.PINK        # "what a practitioner knows" edit
C_FINAL = S.YELLOW    # composed / adopted result, the key idea
C_LIB = S.ORANGE      # experience library (second level)
C_BAD = S.RED         # failure, cost
C_GOOD = S.GREEN      # supported by evidence


# ── Shared helpers ───────────────────────────────────────────────────────
def centered(s: str, size: int, color: str = S.WHITE, **kw) -> VGroup:
    """Multi-line text with every line centred (Text alone left-aligns them)."""
    return VGroup(*[text(line, size, color, **kw) for line in s.split("\n")]) \
        .arrange(DOWN, buff=size * 0.005)


def card(label: str, color: str = S.WHITE, w: float = 3.0, h: float = 0.8,
         size: int = 24, fill: float = 0.12, label_color: str | None = None) -> VGroup:
    """Rounded box with centred text; the text shrinks to fit the box."""
    r = RoundedRectangle(corner_radius=0.12, width=w, height=h, stroke_color=color,
                         stroke_width=2.5, fill_color=color, fill_opacity=fill)
    t = centered(label, size, label_color or S.WHITE)
    if t.width > w - 0.25:
        t.scale_to_fit_width(w - 0.25)
    if t.height > h - 0.15:
        t.scale_to_fit_height(h - 0.15)
    t.move_to(r)
    return VGroup(r, t)


def arrow(a, b, color: str = S.GREY, buff: float = 0.1) -> Arrow:
    return Arrow(a, b, buff=buff, color=color, stroke_width=3,
                 max_tip_length_to_length_ratio=0.15, max_stroke_width_to_length_ratio=8)


def note(s: str, color: str = S.GREY, size: int = 20) -> Text:
    return text(s, size, color).to_edge(DOWN, buff=S.EDGE_BUFF)


def heading(s: str, color: str = S.WHITE, size: int = 34) -> Text:
    return text(s, size, color).to_edge(UP, buff=S.EDGE_BUFF)


def question() -> VGroup:
    t = centered("Can a harness be improved automatically\non a new task, with no answer key?",
                 34, C_FINAL)
    box = RoundedRectangle(corner_radius=0.15, width=t.width + 0.7, height=t.height + 0.45,
                           stroke_color=C_FINAL, stroke_width=2, fill_color=S.BG, fill_opacity=0.95)
    return VGroup(box, t).to_edge(UP, buff=S.EDGE_BUFF)


class Beats(ExplainerScene):
    """Iterates this scene's narration and offers a fade-everything helper."""

    def lines(self):
        return iter(NARRATION[type(self).__name__])

    def clear_stage(self, run_time: float = 0.6):
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)


# ── 1. Hook ──────────────────────────────────────────────────────────────
class S1_Hook(Beats):
    def construct(self):
        say = self.lines()
        xs = (-3.4, 3.4)
        models = [card("same model\nsame weights", C_MODEL, 2.6, 1.2, 24).move_to([x, 0.2, 0])
                  for x in xs]
        scores = [text("74.0%", 56, S.GREY, weight="BOLD").move_to([xs[0], -2.0, 0]),
                  text("83.4%", 56, C_FINAL, weight="BOLD").move_to([xs[1], -2.0, 0])]
        src = note("Gemini 3.5 Flash · WorkBuddy-Bench office tasks · larger budget (k = 5) · "
                   "mean of three runs, from the paper", size=18)

        with self.narrate(next(say)) as t:
            self.play(*[FadeIn(m) for m in models], FadeIn(src), run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(Write(scores[0]), run_time=0.8)
            self.wait(t.duration * 0.15)
            self.play(Write(scores[1]), run_time=0.8)

        def shell(x, color, labels):
            frame = RoundedRectangle(corner_radius=0.25, width=4.4, height=2.7,
                                     stroke_color=color, stroke_width=3).move_to([x, 0.2, 0])
            top = text(labels[0], 20, color).move_to([x, 1.18, 0])
            bot = text(labels[1], 20, color).move_to([x, -0.78, 0])
            return VGroup(frame, top, bot)

        thin = shell(xs[0], S.GREY, ("starting harness", "nearly empty"))
        rich = shell(xs[1], C_HARN, ("instructions · memory", "tools · skills · scripts"))
        word = text("harness", 40, C_HARN, weight="BOLD").move_to([0, 2.5, 0])
        with self.narrate(next(say)) as t:
            self.play(Create(thin[0]), Create(rich[0]), run_time=1.2)
            self.play(FadeIn(thin[1:]), FadeIn(rich[1:]), run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(Write(word), run_time=0.9)

        with self.narrate(next(say)) as t:
            self.play(FadeOut(word), FadeOut(src), run_time=0.5)
            self.play(FadeIn(question(), shift=DOWN * 0.3), run_time=1.0)

        with self.narrate(next(say)) as t:
            self.clear_stage()
            title = VGroup(
                text("Harness²", 96, C_FINAL, weight="BOLD"),
                text("Recursive Agent Harnessing for an Open World", 30, S.WHITE),
                text("Google Cloud AI Research + Northwestern University, 2026", 22, S.GREY),
            ).arrange(DOWN, buff=0.4)
            self.play(FadeIn(title, shift=UP * 0.3), run_time=1.2)


# ── 2. What a harness is ─────────────────────────────────────────────────
class S2_Harness(Beats):
    def construct(self):
        say = self.lines()
        model = card("model\n(frozen)", C_MODEL, 2.5, 1.7, 28, 0.25).move_to([0, 0.3, 0])
        io_in = text("text in", 20, S.GREY).move_to([0, 2.2, 0])
        io_out = text("text out", 20, S.GREY).move_to([0, -1.55, 0])
        a_in = arrow(io_in.get_bottom(), model.get_top())
        a_out = arrow(model.get_bottom(), io_out.get_top())
        io = VGroup(io_in, io_out, a_in, a_out)

        with self.narrate(next(say)) as t:
            self.play(FadeIn(model, scale=0.9), run_time=1.0)
            self.play(FadeIn(io), run_time=1.0)

        def column(x, names, ys):
            return VGroup(*[card(n, C_HARN, 3.4, 0.7, 24).move_to([x, y, 0])
                            for n, y in zip(names, ys)])

        left = column(-4.7, ["system prompt", "guardrails", "long-term memory", "tool guidance"],
                      [1.9, 0.9, -0.1, -1.1])
        right = column(4.7, ["skills", "subagents", "scripts"], [1.9, 0.9, -0.1])
        left_h = text("always on", 30, C_BAD).move_to([-4.7, 2.95, 0])
        right_h = text("on demand", 30, C_GOOD).move_to([4.7, 2.95, 0])

        with self.narrate(next(say)) as t:
            self.play(FadeOut(io), FadeIn(left_h), run_time=0.8)
            for c in left:
                self.play(FadeIn(c, shift=RIGHT * 0.3), run_time=t.duration * 0.12)

        meter_box = Rectangle(width=3.4, height=0.35, stroke_color=S.GREY, stroke_width=2) \
            .move_to([-4.7, -2.3, 0])
        fill = Rectangle(width=0.4, height=0.35, stroke_width=0, fill_color=C_BAD, fill_opacity=0.85) \
            .move_to(meter_box.get_left(), aligned_edge=LEFT)
        meter_lab = text("context used on every run", 20, C_BAD).move_to([-4.7, -2.8, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(meter_box), FadeIn(fill), FadeIn(meter_lab), run_time=0.6)
            for w in (1.2, 2.1, 3.0):
                new = fill.copy().stretch_to_fit_width(w).move_to(meter_box.get_left(), aligned_edge=LEFT)
                self.play(Transform(fill, new), Indicate(left, color=C_BAD, scale_factor=1.02),
                          run_time=t.duration * 0.22)

        with self.narrate(next(say)) as t:
            self.play(FadeIn(right_h), run_time=0.5)
            for c in right:
                self.play(FadeIn(c, shift=LEFT * 0.3), run_time=t.duration * 0.14)

        plugin = card("plugin", C_FINAL, 2.6, 0.75, 26).move_to([0, -2.3, 0])
        loop = VGroup(
            CurvedArrow(model.get_left() + DOWN * 0.3, plugin.get_left(), angle=PI / 3,
                        color=C_FINAL, stroke_width=3, tip_length=0.18),
            CurvedArrow(plugin.get_right(), model.get_right() + DOWN * 0.3, angle=PI / 3,
                        color=C_FINAL, stroke_width=3, tip_length=0.18),
        )
        loop_lab = text("in the tool loop", 22, C_FINAL).move_to([0, -3.15, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(plugin), run_time=0.8)
            self.play(Create(loop), FadeIn(loop_lab), run_time=1.5)
            self.wait(t.duration * 0.2)
            self.play(Indicate(plugin, color=C_FINAL), run_time=1.0)


# ── 3. Naive approach ────────────────────────────────────────────────────
def role_table(title: str, rows: list[str], x: float) -> tuple[VGroup, VGroup]:
    head = text(title, 26, S.GREY).move_to([x, 2.2, 0])
    cells = VGroup(*[card(r, S.GREY, 3.0, 0.75, 26).move_to([x, 1.1 - i * 1.05, 0])
                     for i, r in enumerate(rows)])
    return VGroup(head), cells


class S3_Naive(Beats):
    def construct(self):
        say = self.lines()
        h1, left = role_table("roles people left", ["HR", "Sales", "Engineer"], -3.6)
        h2, right = role_table("open positions", ["HR Manager", "Sales", "Engineer"], 3.6)
        example = note("Illustrative example, built on one in the released Harness² prompts", size=18)

        with self.narrate(next(say)) as t:
            self.play(FadeIn(h1), FadeIn(left), FadeIn(example), run_time=1.0)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(h2), FadeIn(right), run_time=1.0)

        links = [Line(left[i].get_right(), right[i].get_left(), color=C_GOOD, stroke_width=4)
                 for i in (1, 2)]
        done = card("report: done", C_GOOD, 2.6, 0.7, 24).move_to([0, -2.4, 0])
        miss = text("no exact match", 22, C_BAD).move_to([0, 1.1, 0])
        with self.narrate(next(say)) as t:
            self.play(*[Create(l) for l in links], run_time=1.2)
            self.play(left[0][0].animate.set_stroke(C_BAD), right[0][0].animate.set_stroke(C_BAD),
                      FadeIn(miss), run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(left[0].animate.set_opacity(0.15), FadeOut(miss), run_time=1.0)
            self.play(FadeIn(done, shift=UP * 0.2), run_time=0.6)

        prompt_box = RoundedRectangle(corner_radius=0.15, width=6.4, height=5.2,
                                      stroke_color=C_HARN, stroke_width=3).move_to([-3.2, -0.2, 0])
        prompt_lab = text("system prompt", 24, C_HARN).next_to(prompt_box, UP, buff=0.15)
        advice = ["Double-check your work.", "Be thorough.", "Be careful with names."]
        more = ["Verify every file.", "Think step by step.", "Re-read the request.",
                "Do not skip rows.", "Check again before finishing."]
        lines = VGroup(*[text(s, 24, S.WHITE) for s in advice + more])
        for i, line in enumerate(lines):
            line.move_to([-6.1, 2.05 - i * 0.62, 0], aligned_edge=LEFT)

        with self.narrate(next(say)) as t:
            self.clear_stage()
            self.play(Create(prompt_box), FadeIn(prompt_lab), run_time=0.8)
            for line in lines[:3]:
                self.play(FadeIn(line, shift=RIGHT * 0.2), run_time=t.duration * 0.18)

        q = centered("Did any of this change\nwhat the agent does?", 34, C_BAD) \
            .move_to([3.6, 0.4, 0])
        with self.narrate(next(say)) as t:
            self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.2) for l in lines[3:]],
                                  lag_ratio=0.5), run_time=t.duration * 0.4)
            self.play(FadeIn(q), run_time=1.0)

        ask = VGroup(
            text("No answer key.", 48, S.WHITE, weight="BOLD"),
            text("What else could you observe?", 38, C_FINAL),
        ).arrange(DOWN, buff=0.5)
        with self.narrate(next(say)) as t:
            self.clear_stage()
            self.play(FadeIn(ask), run_time=1.0)
        self.wait(S.PONDER)


# ── 4. Propose, Probe, Compose ───────────────────────────────────────────
class S4_ProposeProbeCompose(Beats):
    def construct(self):
        say = self.lines()
        xs = (-4.6, 0.0, 4.6)
        steps = VGroup(*[text(s, 30, S.GREY) for s in ("1  Propose", "2  Probe", "3  Compose")]) \
            .arrange(RIGHT, buff=1.6).to_edge(UP, buff=S.EDGE_BUFF)

        def light(i):
            return AnimationGroup(*[s.animate.set_color(C_FINAL if j == i else S.GREY)
                                    for j, s in enumerate(steps)])

        base = card("base harness", S.GREY, 3.8, 1.0, 26).move_to([xs[0], 1.9, 0])
        inv = card("+ script:\nlist unmatched rows", C_INV, 3.8, 1.0, 24).move_to([xs[1], 1.9, 0])
        dom = card("+ rule:\nreconcile role names", C_DOM, 3.8, 1.0, 24).move_to([xs[2], 1.9, 0])
        inv_tag = text("how the agent works", 20, C_INV).next_to(inv, UP, buff=0.12)
        dom_tag = text("what a practitioner knows", 20, C_DOM).next_to(dom, UP, buff=0.12)
        who = note("editor in the paper: Claude Opus 4.8, not the model doing the task", size=20)

        with self.narrate(next(say)) as t:
            self.play(FadeIn(steps), run_time=0.8)
            self.play(FadeIn(base), run_time=0.8)
            again = CurvedArrow(base.get_right() + UP * 0.25, base.get_right() + DOWN * 0.25,
                                angle=-PI * 1.2, color=C_FINAL, tip_length=0.15)
            self.wait(t.duration * 0.3)
            self.play(Create(again), run_time=1.0)
        self.play(FadeOut(again), run_time=0.3)

        with self.narrate(next(say)) as t:
            self.play(light(0), run_time=0.5)
            a1 = arrow(base.get_right(), inv.get_left(), C_INV)
            self.wait(t.duration * 0.3)
            self.play(GrowArrow(a1), run_time=0.6)
            self.play(FadeIn(inv), FadeIn(inv_tag), FadeIn(who), run_time=0.9)

        with self.narrate(next(say)) as t:
            self.play(FadeOut(a1), FadeOut(who), run_time=0.3)
            self.play(FadeIn(dom, shift=LEFT * 0.3), FadeIn(dom_tag), run_time=1.0)

        boxes = VGroup(*[RoundedRectangle(corner_radius=0.12, width=3.8, height=1.5,
                                          stroke_color=c, stroke_width=2.5).move_to([x, -0.45, 0])
                         for x, c in zip(xs, (S.GREY, C_INV, C_DOM))])
        downs = VGroup(*[arrow(top.get_bottom(), box.get_top(), top[0].get_color())
                         for top, box in zip((base, inv, dom), boxes)])
        runs = VGroup(*[text("running the task…", 20, S.GREY).move_to(b) for b in boxes])
        with self.narrate(next(say)) as t:
            self.play(light(1), run_time=0.5)
            self.play(*[GrowArrow(a) for a in downs], run_time=1.0)
            self.play(Create(boxes), FadeIn(runs), run_time=1.2)

        out = [
            centered("HR row dropped\nsilently", 24, C_BAD),
            centered("prints:\nunmatched → HR", 24, S.WHITE),
            centered("HR → HR Manager\nrow kept", 24, C_GOOD),
        ]
        for o, b in zip(out, boxes):
            o.move_to(b)
        with self.narrate(next(say)) as t:
            for r, o in zip(runs, out):
                self.play(ReplacementTransform(r, o), run_time=0.8)
                self.wait(t.duration * 0.18)

        final = card("composed harness:  script + rule", C_FINAL, 6.4, 0.95, 28) \
            .move_to([0, -2.55, 0])
        ups = VGroup(arrow(boxes[0].get_bottom(), final.get_left(), S.GREY),
                     arrow(boxes[1].get_bottom(), final.get_top(), C_FINAL),
                     arrow(boxes[2].get_bottom(), final.get_right(), C_FINAL))
        keep = text("or KEEP_BASE: change nothing", 22, S.GREY).move_to([0, -3.5, 0])
        with self.narrate(next(say)) as t:
            self.play(light(2), run_time=0.5)
            self.play(*[GrowArrow(a) for a in ups], run_time=1.0)
            self.play(FadeIn(final, scale=0.9), run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(keep), run_time=0.8)


# ── 4b. A real case ──────────────────────────────────────────────────────
class S4b_RealCase(Beats):
    def construct(self):
        say = self.lines()
        head = heading("a real case from the paper (JobBench)", size=30)
        task = card("schedule + roster + budget files  →  production documents", S.GREY,
                    10.5, 0.8, 26).move_to([0, 2.3, 0])
        before = VGroup(text("first run", 24, S.GREY), text("43.1", 72, C_BAD, weight="BOLD")) \
            .arrange(DOWN, buff=0.2).move_to([-5.0, 0.0, 0])
        fails = VGroup(card("files never cross-checked", C_BAD, 5.0, 0.8, 24),
                       card("outputs never reopened", C_BAD, 5.0, 0.8, 24)) \
            .arrange(DOWN, buff=0.3).move_to([0, 0.0, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), FadeIn(task), run_time=1.0)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(before), run_time=0.8)
            self.wait(t.duration * 0.15)
            self.play(FadeIn(fails), run_time=1.0)

        edits = VGroup(
            card("guardrail:\ninventory and reconcile", C_INV, 4.4, 1.0, 24).move_to([-0.2, 0.55, 0]),
            card("script:\nreopen every output", C_INV, 4.4, 1.0, 24).move_to([4.5, 0.55, 0]),
            card("skill:\nreconciliation steps", C_DOM, 4.4, 1.0, 24).move_to([-0.2, -0.75, 0]),
            card("tool guidance:\nnumber formats", C_DOM, 4.4, 1.0, 24).move_to([4.5, -0.75, 0]),
        )
        with self.narrate(next(say)) as t:
            self.play(FadeOut(fails), before.animate.move_to([-5.0, -0.1, 0]), run_time=0.8)
            self.play(FadeIn(edits[:2], shift=LEFT * 0.3), run_time=1.0)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(edits[2:], shift=LEFT * 0.3), run_time=1.0)

        after = VGroup(text("rerun, all four kept", 26, S.GREY),
                       text("77.8", 72, C_GOOD, weight="BOLD")).arrange(RIGHT, buff=0.5) \
            .move_to([0, -2.4, 0])
        src = note("Gemini 3.5 Flash, OpenCode · one example chosen by the authors · paper, Figure 9",
                   size=18)
        with self.narrate(next(say)) as t:
            self.play(FadeIn(after, shift=UP * 0.3), run_time=1.2)
            self.play(FadeIn(src), run_time=0.6)


# ── 5. Objection ─────────────────────────────────────────────────────────
class S5_NoAnswerKey(Beats):
    def construct(self):
        say = self.lines()
        q = centered("Without an answer key, how does it\nknow which run was better?", 40)
        with self.narrate(next(say)):
            self.play(FadeIn(q), run_time=1.0)

        head = text("composer's notes (illustrative)", 24, S.GREY).move_to([0, 2.0, 0])
        rows = [
            ("kept", C_GOOD, "list unmatched rows", "probe printed HR as a leftover"),
            ("kept", C_GOOD, "reconcile role names", "HR row survived into the output"),
            ("dropped", C_BAD, "longer system prompt", "no change seen in any trace"),
        ]
        table = VGroup()
        for i, (verb, color, edit, why) in enumerate(rows):
            y = 1.0 - i * 1.0
            table.add(VGroup(
                text(verb, 26, color, weight="BOLD").move_to([-5.8, y, 0]),
                text(edit, 24, S.WHITE).move_to([-2.6, y, 0]),
                text("because", 20, S.GREY).move_to([0.3, y, 0]),
                text(why, 24, C_FINAL).move_to([3.9, y, 0]),
            ))
        with self.narrate(next(say)) as t:
            self.play(q.animate.scale(0.65).to_edge(UP, buff=S.EDGE_BUFF), run_time=0.8)
            self.wait(t.duration * 0.25)
            self.play(FadeIn(head), run_time=0.5)
            for row in table:
                self.play(FadeIn(row, shift=UP * 0.2), run_time=0.7)
                self.wait(t.duration * 0.08)

        quote = card("“Agreement is support, not independent proof.”", C_FINAL, 10.0, 1.0, 30) \
            .move_to([0, -2.3, 0])
        source = text("from the composer prompt in Google's released code", 20, S.GREY) \
            .move_to([0, -3.25, 0])
        with self.narrate(next(say)) as t:
            self.wait(t.duration * 0.45)
            self.play(FadeIn(quote), FadeIn(source), run_time=1.0)


# ── 6. Budget: parallel and sequential ───────────────────────────────────
def node(label: str, color: str, pos, r: float = 0.3) -> VGroup:
    c = Circle(radius=r, stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.25)
    c.move_to(pos)
    return VGroup(c, text(label, 18, S.WHITE).move_to(pos))


class S6_Budget(Beats):
    def construct(self):
        say = self.lines()
        # parallel (left)
        ph = text("parallel: go wide", 28, C_FINAL).move_to([-3.6, 3.3, 0])
        base = node("base", S.GREY, [-6.1, 0.6, 0], 0.4)
        ys = [2.5, 1.75, 1.0, 0.2, -0.55, -1.3]
        cands = VGroup(*[node("how" if i < 3 else "know", C_INV if i < 3 else C_DOM,
                              [-3.9, y, 0], 0.32) for i, y in enumerate(ys)])
        finals = VGroup(*[node(f"F{i + 1}", C_FINAL, [-1.3, y, 0], 0.36)
                          for i, y in enumerate((1.75, 0.6, -0.55))])
        e1 = VGroup(*[Line(base.get_right(), c.get_left(), color=S.DIM, stroke_width=2) for c in cands])
        e2 = VGroup(*[Line(c.get_right(), f.get_left(), color=S.DIM, stroke_width=1.5)
                      for c in cands for f in finals])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(ph), FadeIn(base), run_time=0.8)
            self.wait(t.duration * 0.15)
            self.play(Create(e1), FadeIn(cands), run_time=1.5)
            self.wait(t.duration * 0.15)
            self.play(Create(e2), FadeIn(finals), run_time=1.5)

        # sequential (right)
        sh = text("sequential: go deep", 28, C_FINAL).move_to([3.6, 3.3, 0])
        chain = VGroup()
        edges = VGroup()
        prev = node("base", S.GREY, [1.0, 0.6, 0], 0.4)
        chain.add(prev)
        for i in range(3):
            x = 2.5 + i * 1.7
            a = node("how", C_INV, [x, 1.75, 0], 0.32)
            b = node("know", C_DOM, [x, -0.55, 0], 0.32)
            c = node(f"C{i + 1}", C_FINAL, [x + 0.75, 0.6, 0], 0.36)
            for m in (a, b):
                edges.add(Line(prev.get_center(), m.get_center(), color=S.DIM, stroke_width=2)
                          .scale(0.7))
                edges.add(Line(m.get_center(), c.get_center(), color=S.DIM, stroke_width=2)
                          .scale(0.6))
            chain.add(VGroup(a, b, c))
            prev = c
        with self.narrate(next(say)) as t:
            self.play(FadeIn(sh), FadeIn(chain[0]), run_time=0.6)
            k = 0
            for group in chain[1:]:
                self.play(Create(edges[k:k + 4]), FadeIn(group), run_time=t.duration * 0.24)
                k += 4

        count = text("4k runs  =  k base  +  2k candidates  +  k finals", 30, S.WHITE) \
            .move_to([0, -2.2, 0])
        pick = text("blind selector: reads outputs only, picks one of the k finals", 24, C_FINAL) \
            .move_to([0, -3.1, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeIn(count, shift=UP * 0.2), run_time=1.0)
            self.wait(t.duration * 0.35)
            self.play(FadeIn(pick), run_time=1.0)

        floor, scale = 60.0, 0.22
        bars = VGroup()
        for x, v, lab, color in ((-3.0, 73.4, "base harness", S.GREY),
                                 (0.0, 76.5, "k = 1", C_HARN),
                                 (3.0, 80.8, "k = 5", C_FINAL)):
            h = (v - floor) * scale
            bar = Rectangle(width=1.6, height=h, stroke_width=0, fill_color=color, fill_opacity=0.85)
            bar.move_to([x, -2.2, 0], aligned_edge=DOWN)
            bars.add(VGroup(bar, text(f"{v:.1f}", 30, color).next_to(bar, UP, buff=0.15),
                            text(lab, 24, S.WHITE).move_to([x, -2.6, 0])))
        title = heading("WorkBuddy-Bench code tasks, parallel mode", size=30)
        foot = note("Gemini 3.5 Flash, OpenCode · axis starts at 60 · paper, Table 1 and Figure 5",
                    size=18)
        with self.narrate(next(say)):
            self.clear_stage()
            self.play(FadeIn(title), FadeIn(foot), run_time=0.6)
            for b in bars:
                self.play(GrowFromEdge(b[0], DOWN), FadeIn(b[1:]), run_time=0.8)


# ── 7. Harnessing the harnessing ─────────────────────────────────────────
class S7_Squared(Beats):
    def construct(self):
        say = self.lines()
        tasks = VGroup(*[card(f"task {i + 1}", C_HARN, 2.8, 1.0, 28).move_to([x, 1.8, 0])
                         for i, x in enumerate((-4.5, 0, 4.5))])
        lessons = VGroup(*[text("lesson", 26, C_FINAL).next_to(tk, DOWN, buff=0.3) for tk in tasks])
        with self.narrate(next(say)) as t:
            for tk, ls in zip(tasks, lessons):
                self.play(FadeIn(tk), run_time=0.5)
                self.play(FadeIn(ls), run_time=0.4)
                self.play(FadeOut(ls, shift=DOWN * 0.6), run_time=t.duration * 0.12)

        head = heading("reflector: what did each edit do?  (illustrative)", size=30)
        rows = [
            ("script: list unmatched rows", "helped", C_GOOD),
            ("rule: reconcile role names", "helped", C_GOOD),
            ("auto-retry plugin", "hurt", C_BAD),
            ("longer system prompt", "no observed effect", S.GREY),
            ("new skill + new memory", "confounded", C_FINAL),
        ]
        table = VGroup()
        for i, (edit, verdict, color) in enumerate(rows):
            y = 1.9 - i * 0.85
            table.add(VGroup(card(edit, S.GREY, 5.4, 0.68, 24).move_to([-2.5, y, 0]),
                             card(verdict, color, 3.6, 0.68, 24).move_to([2.6, y, 0])))
        with self.narrate(next(say)) as t:
            self.clear_stage()
            self.play(FadeIn(head), run_time=0.5)
            self.wait(t.duration * 0.25)
            for row in table:
                self.play(FadeIn(row, shift=UP * 0.15), run_time=t.duration * 0.11)

        why = text("two changes at once → cause unknown", 26, C_FINAL).move_to([0, -2.6, 0])
        with self.narrate(next(say)) as t:
            self.play(*[r.animate.set_opacity(0.25) for r in table[:4]], FadeIn(why), run_time=0.8)
            self.play(Indicate(table[4], color=C_FINAL, scale_factor=1.05), run_time=1.2)

        lib = card("library (one per domain)\nadopted harness + lesson", C_LIB, 5.6, 1.3, 26) \
            .move_to([0, -2.2, 0])
        t1 = card("task 1", C_HARN, 2.8, 1.0, 28).move_to([-4.5, 1.8, 0])
        lesson = VGroup(
            text("cue:  when two files are joined on names", 24, S.WHITE),
            text("lesson:  add a script that lists unmatched rows", 24, S.WHITE),
            text("evidence:  the probe that printed the leftover", 24, S.WHITE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        lbox = SurroundingRectangle(lesson, color=C_LIB, buff=0.25, corner_radius=0.12)
        entry = VGroup(lbox, lesson).move_to([2.0, 1.8, 0])
        with self.narrate(next(say)) as t:
            self.clear_stage()
            self.play(FadeIn(t1), FadeIn(entry), run_time=1.0)
            self.wait(t.duration * 0.3)
            self.play(FadeIn(lib), run_time=0.8)
            dot = Dot(entry.get_bottom(), color=C_LIB, radius=0.14)
            self.play(dot.animate.move_to(lib.get_top()), run_time=1.0)
            self.remove(dot)

        t2 = card("task 2\nstarts from base harness", C_HARN, 4.0, 1.1, 24).move_to([-3.6, 1.8, 0])
        editors = card("editors", C_INV, 2.8, 1.0, 28).move_to([3.6, 1.8, 0])
        a_run = arrow(t2.get_right(), editors.get_left())
        run_lab = text("trace", 20, S.GREY).next_to(a_run, UP, buff=0.1)
        a_lib = arrow(lib.get_top(), editors.get_bottom(), C_LIB)
        lib_lab = text("read · borrow · re-check", 22, C_LIB).move_to([3.9, -0.1, 0])
        with self.narrate(next(say)) as t:
            self.play(FadeOut(entry), ReplacementTransform(t1, t2), run_time=1.0)
            self.play(FadeIn(editors), GrowArrow(a_run), FadeIn(run_lab), run_time=1.0)
            self.wait(t.duration * 0.25)
            self.play(GrowArrow(a_lib), FadeIn(lib_lab), run_time=1.2)

        model = card("model\n(never changes)", C_MODEL, 3.0, 1.1, 24, 0.3).move_to([0, -0.5, 0])
        inner = RoundedRectangle(corner_radius=0.25, width=6.0, height=2.8, stroke_color=C_HARN,
                                 stroke_width=3).move_to([0, -0.2, 0])
        inner_lab = text("execution harness: improved per task", 22, C_HARN).move_to([0, 0.75, 0])
        outer = RoundedRectangle(corner_radius=0.3, width=9.4, height=4.8, stroke_color=C_LIB,
                                 stroke_width=3).move_to([0, -0.4, 0])
        outer_lab = text("improvement harness: learns across tasks", 24, C_LIB).move_to([0, 1.6, 0])
        big = text("Harness²", 60, C_FINAL, weight="BOLD").to_edge(UP, buff=S.EDGE_BUFF)
        with self.narrate(next(say)) as t:
            self.clear_stage()
            self.play(FadeIn(model), run_time=0.6)
            self.play(Create(inner), FadeIn(inner_lab), run_time=1.2)
            self.wait(t.duration * 0.12)
            self.play(Create(outer), FadeIn(outer_lab), run_time=1.2)
            self.wait(t.duration * 0.12)
            self.play(Write(big), run_time=1.0)


# ── 8. Results ───────────────────────────────────────────────────────────
class S8_Results(Beats):
    def construct(self):
        say = self.lines()
        head = heading("one step: largest gains over the starting harness", size=30)
        stats = VGroup()
        for x, big, name, sub in ((-4.5, "+11.5", "WorkBuddy-Bench", "points · office, web, code"),
                                  (0.0, "+4.5", "JobBench", "points · professional work"),
                                  (4.5, "+11.8", "LAB", "percentage points · legal work")):
            stats.add(VGroup(
                text("up to", 24, S.GREY),
                text(big, 72, C_FINAL, weight="BOLD"),
                text(name, 30, S.WHITE),
                text(sub, 20, S.GREY),
            ).arrange(DOWN, buff=0.25).move_to([x, 0, 0]))
        with self.narrate(next(say)) as t:
            self.play(FadeIn(head), run_time=0.8)
            self.wait(t.duration * 0.25)
            for s in stats:
                self.play(FadeIn(s, shift=UP * 0.3), run_time=0.8)
                self.wait(t.duration * 0.12)

        floor, scale, y0 = 60.0, 0.17, -2.2
        series = (("starting harness", S.GREY), ("Meta-Harness (offline)", C_INV), ("Harness², k = 5", C_FINAL))
        data = (("code", (73.4, 75.5, 80.8)), ("web", (69.9, 75.1, 78.3)),
                ("office", (74.0, 78.6, 83.4)))
        legend = VGroup(*[VGroup(Square(0.22, stroke_width=0, fill_color=c, fill_opacity=0.9),
                                 text(n, 22, S.WHITE)).arrange(RIGHT, buff=0.15)
                          for n, c in series]).arrange(RIGHT, buff=0.8).move_to([0, 2.55, 0])
        groups = VGroup()
        for gx, (name, vals) in zip((-4.5, 0.0, 4.5), data):
            g = VGroup()
            for j, (v, (_, color)) in enumerate(zip(vals, series)):
                bar = Rectangle(width=0.95, height=(v - floor) * scale, stroke_width=0,
                                fill_color=color, fill_opacity=0.9)
                bar.move_to([gx + (j - 1) * 1.1, y0, 0], aligned_edge=DOWN)
                g.add(VGroup(bar, text(f"{v:.1f}", 22, color).next_to(bar, UP, buff=0.1)))
            g.add(text(name, 28, S.WHITE).move_to([gx, y0 - 0.4, 0]))
            groups.add(g)
        head2 = heading("WorkBuddy-Bench score (%)", size=30)
        foot = note("Gemini 3.5 Flash, OpenCode agent · axis starts at 60 · paper, Table 1", size=18)
        with self.narrate(next(say)) as t:
            self.clear_stage()
            self.play(FadeIn(head2), FadeIn(legend), FadeIn(foot), run_time=0.8)
            for j in range(3):
                self.play(*[GrowFromEdge(g[j][0], DOWN) for g in groups],
                          *[FadeIn(g[j][1]) for g in groups],
                          *([FadeIn(g[3]) for g in groups] if j == 0 else []), run_time=1.0)
                self.wait(t.duration * 0.12)

        head3 = heading("remove one piece at a time", size=30)
        cols = ["full method", "no library", "no scoped\neditors", "no composing"]
        xs = (-1.9, 0.6, 3.1, 5.6)
        table = VGroup(*[centered(c, 24, C_FINAL if i == 0 else S.WHITE).move_to([x, 1.3, 0])
                         for i, (c, x) in enumerate(zip(cols, xs))])
        rows = VGroup()
        for y, name, vals in ((0.0, "WorkBuddy-Bench", ("77.5", "74.4", "74.6", "75.9")),
                              (-1.2, "JobBench", ("36.0", "34.2", "32.3", "34.1"))):
            rows.add(VGroup(text(name, 26, S.GREY).move_to([-4.9, y, 0]),
                            *[text(v, 36, C_FINAL if i == 0 else S.WHITE).move_to([x, y, 0])
                              for i, (v, x) in enumerate(zip(vals, xs))]))
        foot3 = note("Gemini 3.5 Flash, OpenCode, k = 1 · paper, Table 3", size=18)
        with self.narrate(next(say)) as t:
            self.clear_stage()
            self.play(FadeIn(head3), FadeIn(foot3), run_time=0.6)
            self.play(FadeIn(table), run_time=1.0)
            self.wait(t.duration * 0.2)
            for r in rows:
                self.play(FadeIn(r, shift=UP * 0.2), run_time=0.8)


# ── 9. Caveats ───────────────────────────────────────────────────────────
class S9_Caveats(Beats):
    def construct(self):
        say = self.lines()
        head = heading("what's easy to miss", C_BAD)
        items = [
            ("cost", "k = 1 already means\n4 runs of the task,\nplus editing and composing"),
            ("the editor", "Claude Opus 4.8 in the main\nresults; same-model tests\n(k = 2) also improved"),
            ("starting point", "a stock agent; vs. the best\nunchanged production agent\nthe lead is +4.6 to +5.8 (k = 5)"),
            ("it can backfire", "nine tasks ended up worse;\none pick scored 55 when\na 95 was available"),
        ]
        cards = VGroup()
        for i, (title, body) in enumerate(items):
            box = RoundedRectangle(corner_radius=0.15, width=6.2, height=2.6, stroke_color=C_BAD,
                                   stroke_width=2)
            content = VGroup(text(title, 32, C_BAD, weight="BOLD"),
                             centered(body, 24)).arrange(DOWN, buff=0.25)
            cards.add(VGroup(box, content).move_to([-3.35 if i % 2 == 0 else 3.35,
                                                    1.2 if i < 2 else -1.7, 0]))
        for i, c in enumerate(cards):
            with self.narrate(next(say)):
                if i == 0:
                    self.play(FadeIn(head), run_time=0.6)
                self.play(FadeIn(c, shift=UP * 0.2), run_time=1.0)


# ── 10. Payoff ───────────────────────────────────────────────────────────
class S10_Payoff(Beats):
    def construct(self):
        say = self.lines()
        q = question()
        with self.narrate(next(say)):
            self.play(FadeIn(q, shift=DOWN * 0.3), run_time=1.0)

        spots = [[-4.6, -0.3, 0], [0, 0.9, 0], [4.6, -0.3, 0], [0, -1.9, 0]]
        labels = [("try it", C_HARN), ("compare what changes", C_INV),
                  ("keep what's supported", C_FINAL), ("write down the lesson", C_LIB)]
        steps = [card(n, c, 4.0, 0.9, 26).move_to(p) for (n, c), p in zip(labels, spots)]
        links = [
            arrow(steps[0].get_top(), steps[1].get_left()),
            arrow(steps[1].get_right(), steps[2].get_top()),
            arrow(steps[2].get_bottom(), steps[3].get_right()),
            arrow(steps[3].get_left(), steps[0].get_bottom()),
        ]
        with self.narrate(next(say)) as t:
            self.wait(t.duration * 0.2)
            for s, a in zip(steps, links):
                self.play(FadeIn(s), run_time=0.6)
                self.play(GrowArrow(a), run_time=0.5)
                self.wait(t.duration * 0.05)

        end = VGroup(
            text("The model doing the work stays the same.", 40, C_MODEL),
            text("Everything around it learns.", 44, C_FINAL, weight="BOLD"),
        ).arrange(DOWN, buff=0.4)
        src = note("Harness², arXiv:2610.14224 · code: github.com/google-research/harness2", size=20)
        with self.narrate(next(say)):
            self.clear_stage()
            self.play(FadeIn(end), FadeIn(src), run_time=1.0)
        self.wait(2.0)
