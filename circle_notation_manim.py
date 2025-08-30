
from __future__ import annotations
from manim import *
import numpy as np
import cmath

# ----------------------------
# Reusable "circle notation" glyph
# ----------------------------
class QubitCircle(VGroup):
    """
    Draws a qubit circle-notation glyph.
    - Outer circle: unit reference
    - Filled inner disk: magnitude (radius = sqrt(probability))
    - Phase line: direction indicates phase (relative to |0> glyph)
    """
    def __init__(self, label: str = r"|0\rangle", prob: float = 1.0, phase_rad: float = 0.0, R: float = 0.8, **kwargs):
        super().__init__(**kwargs)
        self.R = R
        self.prob = prob
        self.phase_rad = phase_rad
        # Base outline
        self.outline = Circle(radius=R, stroke_width=2)
        # Filled magnitude disk (area ∝ probability)
        inner_r = np.sqrt(np.clip(prob, 0.0, 1.0)) * R
        self.fill_disk = Circle(radius=inner_r, color=BLUE, fill_opacity=0.5, stroke_opacity=0)
        # Phase indicator (stick)
        self.phase_line = Line(
            start=ORIGIN, end=RIGHT * (0.9 * R), stroke_width=4
        ).rotate(phase_rad).set_color(GREY_E)
        # Label
        self.label = MathTex(label).scale(0.6).next_to(self.outline, DOWN, buff=0.15)
        self.add(self.outline, self.fill_disk, self.phase_line, self.label)

    def set_prob(self, prob: float, animate: bool = False):
        self.prob = np.clip(prob, 0.0, 1.0)
        new_r = np.sqrt(self.prob) * self.R
        if animate:
            return self.fill_disk.animate.become(Circle(radius=new_r, color=BLUE, fill_opacity=0.5, stroke_opacity=0).move_to(self.outline))
        else:
            self.fill_disk.become(Circle(radius=new_r, color=BLUE, fill_opacity=0.5, stroke_opacity=0).move_to(self.outline))
            return self

    def set_phase(self, phase_rad: float, animate: bool = False):
        self.phase_rad = phase_rad
        if animate:
            return Rotate(self.phase_line, angle=phase_rad - self.phase_line.get_angle(), about_point=self.outline.get_center())
        else:
            self.phase_line.rotate(phase_rad - self.phase_line.get_angle())
            return self

    def set_label(self, text: str):
        self.label.become(MathTex(text).scale(0.6).next_to(self.outline, DOWN, buff=0.15))
        return self


# ----------------------------
# Helper: build two-circle panel for (|0>, |1>)
# ----------------------------
class CirclePanel(VGroup):
    """
    Shows a pair of QubitCircle glyphs for |0> and |1> with an optional caption.
    Phase of |0> is drawn as a reference (usually 0 rad); |1> shows relative phase.
    """
    def __init__(self, p0: float, rel_phase_rad: float, caption: str = "", R: float = 0.8, show_labels: bool = False, **kwargs):
        super().__init__(**kwargs)
        
        # Create circles without labels to avoid overlap
        self.left = QubitCircle(label="" if not show_labels else r"|0\rangle", prob=p0, phase_rad=0.0, R=R)
        self.right = QubitCircle(label="" if not show_labels else r"|1\rangle", prob=1 - p0, phase_rad=rel_phase_rad, R=R)
        self.arrange(RIGHT, buff=1.3)
        
        # Only add caption if explicitly provided and not empty
        self.caption = None
        if caption and caption.strip():
            self.caption = MathTex(caption).scale(0.7)
            self.caption.next_to(self, UP, buff=0.2)
            self.add(self.caption)
        
        self.add(self.left, self.right)
     
    def animate_to(self, p0: float = None, rel_phase_rad: float = None, run_time: float = 1.2):
        anims = []
        if p0 is not None:
            anims.append(self.left.set_prob(p0, animate=True))
            anims.append(self.right.set_prob(1 - p0, animate=True))
        if rel_phase_rad is not None:
            anims.append(self.right.set_phase(rel_phase_rad, animate=True))
        return AnimationGroup(*anims, lag_ratio=0.0, run_time=run_time)

# ----------------------------
# Scene 1: Intro + explanation of the glyph
# ----------------------------
class CircleNotationIntro(Scene):
    def construct(self):
        
        # Title at the very top of the screen
        title = Text("Circle notation for a single qubit", font_size=36)
        title.to_edge(UP, buff=0.2)  # Position at top edge with small buffer
        self.play(Write(title))

        # Create two separate circles with some spacing
        spacing = 4.0  # Distance between circle centers
        radius = 1.2
        
        # Left circle for |0> state
        left_circle = Circle(radius=radius, color=BLUE, stroke_width=3).shift(LEFT * spacing/2)
        left_fill = Circle(radius=0.01, fill_opacity=0.6, fill_color=BLUE, stroke_width=0).shift(LEFT * spacing/2)
        left_phase_line = Line(
            start=left_circle.get_center(), 
            end=left_circle.get_center() + UP * radius,  # Points UP like in your image
            color=BLUE, stroke_width=4
        )
        left_label = MathTex("|0\\rangle").next_to(left_circle, DOWN, buff=0.3)
        
        # Right circle for |1> state  
        right_circle = Circle(radius=radius, color=RED, stroke_width=3).shift(RIGHT * spacing/2)
        right_fill = Circle(radius=0.01, fill_opacity=0.6, fill_color=RED, stroke_width=0).shift(RIGHT * spacing/2)
        right_phase_line = Line(
            start=right_circle.get_center(), 
            end=right_circle.get_center() + UP * radius,  # Points UP like in your image
            color=RED, stroke_width=4
        )
        right_label = MathTex("|1\\rangle").next_to(right_circle, DOWN, buff=0.3)
        
        # Show both circles initially (both start small, no phase lines yet)
        self.play(
            FadeIn(left_circle), FadeIn(left_fill), FadeIn(left_label),
            FadeIn(right_circle), FadeIn(right_fill), FadeIn(right_label)
        )

        # Animate to |0> state - fill left circle and show its phase line
        caption_0 = MathTex("|0\\rangle").scale(1.2)
        caption_0.next_to(left_circle, DOWN, buff=2.0)
        
        self.play(
            left_fill.animate.scale_to_fit_width(2 * radius),  # Fill left circle completely
            FadeIn(left_phase_line),  # Show phase line only for |0⟩
            FadeIn(caption_0)
        )
        self.wait(1)
        self.play(FadeOut(caption_0))

        # --- Annotation explaining the representation
        mag_brace = Brace(left_circle, DOWN, buff=1.2)  # Increase buff to avoid overlapping with |0⟩ label
        mag_text = mag_brace.get_text("area $\\beta$ probability")
        
        # Phase annotation that points to the visible phase line
        phase_arrow_left = Arrow(start=UP*2, end=left_phase_line.get_center() + UP*0.3, buff=0.1)
        phase_text = Text("line shows phase", font_size=24).move_to(UP*2.5)
        
        self.play(GrowFromCenter(mag_brace), FadeIn(mag_text))
        self.play(FadeIn(phase_text), FadeIn(phase_arrow_left))
        
        self.wait(2)
        self.play(FadeOut(mag_brace), FadeOut(mag_text), FadeOut(phase_text), 
                 FadeOut(phase_arrow_left))

        # --- Transition to |1> state
        caption_1 = MathTex("|1\\rangle").scale(1.2)
        caption_1.next_to(right_circle, DOWN, buff=2.0)
        
        self.play(
            left_fill.animate.scale(0.01/radius),  # Shrink left circle to nearly empty
            FadeOut(left_phase_line),  # Remove phase line from |0⟩
            right_fill.animate.scale_to_fit_width(2 * radius),  # Fill right circle completely
            FadeIn(right_phase_line),  # Show phase line only for |1⟩
            FadeIn(caption_1)
        )
        self.wait(1)
        self.play(FadeOut(caption_1))

        # --- Transition to equal superposition
        caption_super = MathTex(r"0.707|0\rangle + 0.707|1\rangle").scale(0.9)
        caption_super.next_to(right_circle, DOWN, buff=2.0)
        
        # Both circles half-filled (radius = sqrt(0.5) * full_radius for 50% area)
        half_radius = np.sqrt(0.5) * radius
        self.play(
            left_fill.animate.scale_to_fit_width(2 * half_radius),
            FadeIn(left_phase_line),  # Show phase line for |0⟩ again
            right_fill.animate.scale_to_fit_width(2 * half_radius),
            # right_phase_line already visible
            FadeIn(caption_super)
        )
        self.wait(1)
        self.play(FadeOut(caption_super))

        # --- Show different amplitudes
        caption_amplitudes = MathTex(r"0.95|0\rangle + 0.35|1\rangle").scale(0.9)
        caption_amplitudes.next_to(right_circle, DOWN, buff=2.0)
        
        # Different circle sizes based on probability amplitudes
        # Radius proportional to sqrt(probability) = amplitude
        left_amplitude_radius = 0.95 * radius   # amplitude = 0.95
        right_amplitude_radius = 0.35 * radius  # amplitude = 0.35
        
        # Reset phase lines to original positions (both pointing UP like in your image)
        left_phase_line_reset = Line(
            start=left_circle.get_center(), 
            end=left_circle.get_center() + UP * radius,
            color=BLUE, stroke_width=4
        )
        right_phase_line_reset = Line(
            start=right_circle.get_center(), 
            end=right_circle.get_center() + UP * radius,
            color=RED, stroke_width=4
        )
        
        self.play(
            left_fill.animate.scale_to_fit_width(2 * left_amplitude_radius),
            right_fill.animate.scale_to_fit_width(2 * right_amplitude_radius),
            Transform(left_phase_line, left_phase_line_reset),
            Transform(right_phase_line, right_phase_line_reset),
            FadeIn(caption_amplitudes)
        )
        self.wait(1)
        self.play(FadeOut(caption_amplitudes))

        # --- Show phase difference
        caption_phase = MathTex(r"0.707|0\rangle - 0.707|1\rangle").scale(0.9)
        caption_phase.next_to(right_circle, DOWN, buff=2.0)
        
        # Set specific phase directions to match the reference image
        # Left phase line pointing up (like in the bottom row of your image)
        left_phase_line_up = Line(
            start=left_circle.get_center(), 
            end=left_circle.get_center() + UP * radius,
            color=BLUE, stroke_width=4
        )
        
        # Right phase line pointing down (like in the bottom row of your image)  
        right_phase_line_down = Line(
            start=right_circle.get_center(), 
            end=right_circle.get_center() + DOWN * radius,
            color=RED, stroke_width=4
        )
        
        # Keep half-filled circles and update phase lines
        self.play(
            left_fill.animate.scale_to_fit_width(2 * half_radius),
            right_fill.animate.scale_to_fit_width(2 * half_radius),
            Transform(left_phase_line, left_phase_line_up),
            Transform(right_phase_line, right_phase_line_down),
            FadeIn(caption_phase)
        )
        self.wait(2)
# ----------------------------
# Scene 2: Probability of reading 1 for different superpositions
# Mirrors Fig. 2-3 idea: show p(|1>) across examples (100%, 50%, 50%, 50%, 10%)
# ---------------------------- 
class ProbabilitySuperpositionScene(Scene):
    def construct(self):
        title = Title("Measurement probabilities in quantum superposition")
        self.play(Write(title))
        
        # Add subtitle to clarify this shows probability of measuring |1⟩
        subtitle = Text("Probability of measuring state |1⟩", font_size=18, color=GRAY)
        subtitle.next_to(title, DOWN, buff=0.3)
        self.play(FadeIn(subtitle))
        
        # Parameters for the circles - adjusted for vertical layout
        radius = 0.5  # Slightly smaller circles to fit better vertically
        spacing_x = 1.2  # Horizontal spacing between |0⟩ and |1⟩ circles in each pair
        spacing_y = 1.5  # Vertical spacing between different state pairs
        start_y = 1.2  # Starting Y position (top)
        
        # Define the five superposition states and their probabilities
        states = [
            {"label": "0%", "amp_0": 1.0, "amp_1": 0.0, "phase_0": UP, "phase_1": UP, "desc": "|0⟩"},
            {"label": "100%", "amp_0": 0.0, "amp_1": 1.0, "phase_0": UP, "phase_1": UP, "desc": "|1⟩"},
            {"label": "50%", "amp_0": 0.707, "amp_1": 0.707, "phase_0": UP, "phase_1": UP, "desc": "|+⟩ superposition"},
            {"label": "50%", "amp_0": 0.707, "amp_1": 0.707, "phase_0": UP, "phase_1": DOWN, "desc": "|-⟩ superposition"},
            {"label": "10%", "amp_0": 0.95, "amp_1": 0.32, "phase_0": UP, "phase_1": UP, "desc": "Asymmetric superposition"}
        ]
        
        all_state_groups = []
        
        # Create all state groups but don't show them yet
        for i, state in enumerate(states):
            y_pos = start_y - i * spacing_y  # Each pair goes lower vertically
            
            # |0⟩ circle (left in each pair)
            circle_0 = Circle(radius=radius, color=BLUE, stroke_width=2).move_to([-spacing_x/2, y_pos, 0])
            fill_0 = Circle(radius=0.01, fill_opacity=0.6, fill_color=BLUE, stroke_width=0).move_to([-spacing_x/2, y_pos, 0])
            label_0 = MathTex("|0\\rangle", font_size=20).next_to(circle_0, LEFT, buff=0.2)
            
            # Phase line for |0⟩ 
            phase_0 = Line(
                start=circle_0.get_center(),
                end=circle_0.get_center() + state["phase_0"] * radius * 0.8,
                color=BLUE, stroke_width=2
            )
            
            # |1⟩ circle (right in each pair) 
            circle_1 = Circle(radius=radius, color=RED, stroke_width=2).move_to([spacing_x/2, y_pos, 0])
            fill_1 = Circle(radius=0.01, fill_opacity=0.6, fill_color=RED, stroke_width=0).move_to([spacing_x/2, y_pos, 0])
            label_1 = MathTex("|1\\rangle", font_size=20).next_to(circle_1, RIGHT, buff=0.2)
            
            # Phase line for |1⟩
            phase_1 = Line(
                start=circle_1.get_center(),
                end=circle_1.get_center() + state["phase_1"] * radius * 0.8,
                color=RED, stroke_width=2
            )
            
            # Probability percentage label (to the right of the pair)
            prob_label = Text(state["label"], font_size=28, weight=BOLD).next_to(circle_1, RIGHT, buff=0.8)
            
            # State description label (to the left of the pair)
            desc_label = Text(state["desc"], font_size=16).next_to(circle_0, LEFT, buff=0.8)
            
            # Group all objects for this state
            state_group = {
                'circles': VGroup(circle_0, circle_1),
                'labels': VGroup(label_0, label_1),
                'fills': VGroup(fill_0, fill_1),
                'phases': VGroup(phase_0, phase_1),
                'prob_label': prob_label,
                'desc_label': desc_label,
                'state_data': state
            }
            all_state_groups.append(state_group)
        
        # Animate each state pair one by one
        for i, state_group in enumerate(all_state_groups):
            state = state_group['state_data']
            
            # Show state description first
            self.play(FadeIn(state_group['desc_label']))
            
            # Show circles and labels
            self.play(
                FadeIn(state_group['circles']),
                FadeIn(state_group['labels'])
            )
            
            # Animate the filling and phase lines based on amplitudes
            animations = []
            
            # Show fills first
            self.play(FadeIn(state_group['fills']))
            
            # Animate |0⟩ state
            if state['amp_0'] > 0.01:
                target_radius_0 = state['amp_0'] * radius
                animations.extend([
                    state_group['fills'][0].animate.scale_to_fit_width(2 * target_radius_0),
                    FadeIn(state_group['phases'][0])
                ])
            
            # Animate |1⟩ state  
            if state['amp_1'] > 0.01:
                target_radius_1 = state['amp_1'] * radius
                animations.extend([
                    state_group['fills'][1].animate.scale_to_fit_width(2 * target_radius_1),
                    FadeIn(state_group['phases'][1])
                ])
            
            # Animate the filling and phases
            if animations:
                self.play(*animations)
            
            # Show probability label
            self.play(FadeIn(state_group['prob_label']))
            
            self.wait(0.8)
        
        # Final overview - position below all the circles
        overview_text = Text("Different quantum states yield different measurement probabilities", font_size=20)
        # Position it below the last (bottom) state pair
        last_y_position = start_y - (len(states) - 1) * spacing_y
        overview_text.move_to([0, last_y_position - 1.5, 0])  # 1.0 units below the last pair
        self.play(FadeIn(overview_text))
        self.wait(3)
        self.play(FadeOut(overview_text))
        
        self.wait(2)
# ----------------------------
# Scene 3: Relative phase sweeps (45°, 90°, 180°, 270°, 360°)
# ----------------------------
class RelativePhasesScene(Scene):
    def construct(self):
        title = Text("Relative phases in a single qubit", font_size=32)
        title.to_edge(UP, buff=0.3)  # Closer to top edge
        
        # Add underline below title
        underline = Line(
            start=title.get_left() + LEFT * 0.5,
            end=title.get_right() + RIGHT * 0.5,
            color=WHITE,
            stroke_width=2
        )
        underline.next_to(title, DOWN, buff=0.15)
        
        self.play(Write(title))
        self.play(Create(underline))
        
        # Parameters for the circles - bigger and better spaced
        radius = 0.8  # Bigger circles
        spacing_x = 2.3  # Horizontal spacing between |0⟩ and |1⟩
        spacing_y = 2.8  # Vertical spacing between rows
        x_position = 0.0
        
        # Define the five phase states without descriptions
        phases_data = [
            {"angle": "45°", "phase_deg": 45, "amp_0": 0.707, "amp_1": 0.707},
            {"angle": "90°", "phase_deg": 90, "amp_0": 0.707, "amp_1": 0.707},
            {"angle": "180°", "phase_deg": 180, "amp_0": 0.707, "amp_1": 0.707},
            {"angle": "270°", "phase_deg": 270, "amp_0": 0.707, "amp_1": 0.707},
            {"angle": "360°", "phase_deg": 360, "amp_0": 0.707, "amp_1": 0.707}
        ]
        
        # Calculate starting y position - use more vertical space
        start_y = 2.0  # Start higher since title is at the very top
        
        all_state_groups = []
        
        # Create all state groups
        for i, phase_info in enumerate(phases_data):
            y_pos = start_y - i * spacing_y
            
            # |0⟩ circle (left)
            circle_0 = Circle(radius=radius, color=BLUE, stroke_width=3).move_to([x_position - spacing_x/2, y_pos, 0])
            fill_0 = Circle(radius=0.01, fill_opacity=0.6, fill_color=BLUE, stroke_width=0).move_to([x_position - spacing_x/2, y_pos, 0])
            label_0 = MathTex("|0\\rangle", font_size=24).next_to(circle_0, LEFT, buff=0.3)
            
            # Phase line for |0⟩ - always points UP (0° reference)
            phase_0 = Line(
                start=circle_0.get_center(),
                end=circle_0.get_center() + UP * radius * 0.9,  # Slightly shorter to stay inside
                color=BLUE, stroke_width=4
            )
            
            # Arrow tip for |0⟩
            arrow_tip_0 = Triangle(fill_color=BLUE, fill_opacity=1, stroke_width=0).scale(0.1)
            arrow_tip_0.rotate(-PI/2)  # Point upward
            arrow_tip_0.move_to(phase_0.get_end())
            
            # |1⟩ circle (right) 
            circle_1 = Circle(radius=radius, color=RED, stroke_width=3).move_to([x_position + spacing_x/2, y_pos, 0])
            fill_1 = Circle(radius=0.01, fill_opacity=0.6, fill_color=RED, stroke_width=0).move_to([x_position + spacing_x/2, y_pos, 0])
            label_1 = MathTex("|1\\rangle", font_size=24).next_to(circle_1, RIGHT, buff=0.3)
            
            # Phase line for |1⟩ - direction based on relative phase
            # The phase should rotate CLOCKWISE from UP (which is 0°)
            # In Manim, angles are measured counter-clockwise from RIGHT
            # So we need to adjust: UP is at 90° in Manim's system
            if phase_info["phase_deg"] == 45:
                # 45° clockwise from UP means 45° to the right of vertical
                angle_rad = PI/2 + PI/4  # 90° - 45° = 45° from horizontal
                phase_direction = np.array([np.cos(angle_rad), np.sin(angle_rad), 0])
            elif phase_info["phase_deg"] == 90:
                # 90° clockwise from UP means pointing RIGHT
                phase_direction = LEFT
            elif phase_info["phase_deg"] == 180:
                # 180° from UP means pointing DOWN
                phase_direction = DOWN
            elif phase_info["phase_deg"] == 270:
                # 270° clockwise from UP means pointing LEFT
                phase_direction = RIGHT
            else:  # 360° or 0°
                # 360° means full circle, back to UP
                phase_direction = UP
            
            phase_1 = Line(
                start=circle_1.get_center(),
                end=circle_1.get_center() + phase_direction * radius * 0.9,
                color=RED, stroke_width=4
            )
            
            # Arrow tip for |1⟩
            arrow_tip_1 = Triangle(fill_color=RED, fill_opacity=1, stroke_width=0).scale(0.1)
            arrow_tip_1.rotate(np.arctan2(phase_direction[1], phase_direction[0]) - PI/2)
            arrow_tip_1.move_to(phase_1.get_end())
            
            # Angle label positioned away from the state (to the far right)
            angle_label = Text(phase_info["angle"], font_size=26, weight=BOLD)
            angle_label.move_to([x_position + 3.5, y_pos, 0])  # Moved further right
            
            # Group all objects for this state
            state_group = {
                'circles': VGroup(circle_0, circle_1),
                'labels': VGroup(label_0, label_1),
                'fills': VGroup(fill_0, fill_1),
                'phases': VGroup(phase_0, phase_1),
                'arrow_tips': VGroup(arrow_tip_0, arrow_tip_1),
                'angle_label': angle_label,
                'phase_info': phase_info
            }
            all_state_groups.append(state_group)
        
        # Animate each phase state one by one
        for i, state_group in enumerate(all_state_groups):
            phase_info = state_group['phase_info']
            
            # Show circles and labels
            self.play(
                FadeIn(state_group['circles']),
                FadeIn(state_group['labels']),
                run_time=0.5
            )
            
            # Show fills and animate to equal superposition
            target_radius_0 = phase_info['amp_0'] * radius
            target_radius_1 = phase_info['amp_1'] * radius
            
            self.play(
                FadeIn(state_group['fills']),
                run_time=0.3
            )
            
            self.play(
                state_group['fills'][0].animate.scale_to_fit_width(2 * target_radius_0),
                state_group['fills'][1].animate.scale_to_fit_width(2 * target_radius_1),
                run_time=0.5
            )
            
            # Show phase lines with arrow tips
            self.play(
                FadeIn(state_group['phases']),
                FadeIn(state_group['arrow_tips']),
                run_time=0.5
            )
            
            # Show angle label
            self.play(
                FadeIn(state_group['angle_label']),
                run_time=0.5
            )
            
            self.wait(0.3)
        
        self.wait(2)
# ----------------------------
# Scene 4: Two states with equal relative phase are equivalent visually
# ----------------------------
class EquivalentStates(Scene):
    def construct(self):
        title = Title("Only relative rotation matters")
        self.play(Write(title))
        self.wait(0.2)

        left = CirclePanel(p0=0.7, rel_phase_rad=np.deg2rad(45))
        right = CirclePanel(p0=0.7, rel_phase_rad=np.deg2rad(45))

        left.shift(LEFT * 3 + DOWN * 0.3)
        right.shift(RIGHT * 3 + DOWN * 0.3)
        eq = MathTex("=")
        VGroup(left, eq, right).arrange(RIGHT, buff=1.5).move_to(DOWN * 0.4)

        self.play(FadeIn(left), FadeIn(right), FadeIn(eq))
        self.wait(1.0)


# ----------------------------
# Scene 5: Walk through three textual examples
# ----------------------------
class GuidedExamples(Scene):
    def construct(self):
        title = Title("Guided superpositions")
        self.play(Write(title))
        self.wait(0.2)

        items = [
            (r"\frac{1}{\sqrt{2}}(|0\rangle + |1\rangle)", 0.5, 0),
            (r"0.95|0\rangle + 0.31e^{i\pi/4}|1\rangle \ (\text{norm.})", 0.9, 45),
            (r"\frac{1}{\sqrt{2}}(|0\rangle - |1\rangle)", 0.5, 180),
        ]

        y = 1.6
        for tex, p0, deg in items:
            expr = MathTex(tex).scale(0.8).to_edge(LEFT).shift(UP * y)
            panel = CirclePanel(p0=p0, rel_phase_rad=np.deg2rad(deg))
            panel.next_to(expr, RIGHT, buff=0.5)
            self.play(FadeIn(expr), FadeIn(panel))
            self.wait(0.8)
            y -= 1.6


# ----------------------------
# Convenience combo scene
# ----------------------------
class CircleNotationDemo(Scene):
    """
    Renders a short sequence combining the key scenes.
    Run with:
        manim -pqh circle_notation_manim.py CircleNotationDemo
    """
    def construct(self):
        intro = CircleNotationIntro()
        prob  = ProbabilityExamples()
        phase = PhaseSweep()
        eqv   = EquivalentStates()
        guided= GuidedExamples()

        for s in [intro, prob, phase, eqv, guided]:
            s.render()
            self.add(*s.mobjects)
            self.wait(0.5)
            self.clear()
