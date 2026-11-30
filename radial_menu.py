import cv2
import math
import time


class RadialMenu:

    def __init__(self):

        self.radius = 130
        self.button_radius = 25
        self.core_radius = 70

        # Posicao do menu
        self.x = None
        self.y = None

        # Estados de interacao
        self.hovered = None
        self.pressed_module = None
        self.selected_module = None

        self.previous_pinch = False
        self.dragging = False

        self.offset_x = 0
        self.offset_y = 0

        # Estados de abertura e fechamento
        self.is_open = False
        self.animation_progress = 0.0
        self.animation_duration = 0.30

        # Confirmacao dos gestos
        self.gesture_hold_time = 0.25
        self.pending_gesture = None
        self.gesture_since = None

        self.modules = [
            "3D",
            "DRAW",
            "SYS",
            "FILES",
            "DATA",
            "APPS",
            "VISION",
            "SET"
        ]

        self.start_time = time.perf_counter()
        self.last_animation_time = self.start_time

    def initialize_position(self, width, height):

        if self.x is None:
            self.x = width // 2
            self.y = height // 2

    def update_visibility(self, gesture):

        now = time.perf_counter()

        # Confirmar gesto de abertura ou fechamento
        if gesture in ("OPEN_PALM", "FIST"):

            if gesture != self.pending_gesture:

                self.pending_gesture = gesture
                self.gesture_since = now

            elif now - self.gesture_since >= self.gesture_hold_time:

                if gesture == "OPEN_PALM":
                    self.is_open = True

                elif gesture == "FIST":
                    self.is_open = False

        else:

            self.pending_gesture = None
            self.gesture_since = None

        # Calcular tempo entre frames
        dt = now - self.last_animation_time
        self.last_animation_time = now

        step = dt / self.animation_duration

        # Animacao de abertura
        if self.is_open:

            self.animation_progress = min(
                1.0,
                self.animation_progress + step
            )

        # Animacao de fechamento
        else:

            self.animation_progress = max(
                0.0,
                self.animation_progress - step
            )

    def get_animation_scale(self):

        p = self.animation_progress

        # Smoothstep
        return p * p * (3 - 2 * p)

    def get_button_positions(self, scale=1.0):

        positions = []

        total = len(self.modules)

        for i, label in enumerate(self.modules):

            theta = (
                2 * math.pi * i / total
                - math.pi / 2
            )

            x = int(
                self.x
                + self.radius * scale * math.cos(theta)
            )

            y = int(
                self.y
                + self.radius * scale * math.sin(theta)
            )

            positions.append((label, x, y, theta))

        return positions

    def update(self, cursor, width, height):

        self.initialize_position(width, height)

        self.hovered = None
        clicked = None

        # Bloquear interacoes durante as animacoes
        if not self.is_open or self.animation_progress < 1.0:

            self.dragging = False
            self.pressed_module = None

            self.previous_pinch = (
                cursor.visible and cursor.selected
            )

            return None

        # Cancelar interacao se perder a mao
        if not cursor.visible:

            self.dragging = False
            self.pressed_module = None
            self.previous_pinch = False

            return None

        pinch = cursor.selected

        # Distancia ate o nucleo central
        core_distance = math.hypot(
            cursor.x - self.x,
            cursor.y - self.y
        )

        if core_distance <= self.core_radius:

            self.hovered = "CORE"

        else:

            for label, x, y, theta in self.get_button_positions():

                distance = math.hypot(
                    cursor.x - x,
                    cursor.y - y
                )

                if distance <= self.button_radius:

                    self.hovered = label
                    break

        # Inicio da pinca
        if pinch and not self.previous_pinch:

            if self.hovered == "CORE":

                self.dragging = True

                self.offset_x = self.x - cursor.x
                self.offset_y = self.y - cursor.y

            elif self.hovered is not None:

                clicked = self.hovered
                self.selected_module = clicked

        # Arrastar o menu
        if self.dragging and pinch:

            self.x = int(cursor.x + self.offset_x)
            self.y = int(cursor.y + self.offset_y)

            margin = self.radius + self.button_radius + 5

            self.x = max(
                margin,
                min(width - margin, self.x)
            )

            self.y = max(
                margin,
                min(height - margin, self.y)
            )

        # Final da pinca
# Final da pinca
        if not pinch and self.previous_pinch:

            self.dragging = False
            self.pressed_module = None

        self.previous_pinch = pinch

        return clicked

    def draw(self, frame):

        height, width = frame.shape[:2]

        self.initialize_position(width, height)

        cyan = (255, 255, 0)
        blue = (255, 120, 40)
        purple = (255, 80, 180)
        white = (255, 255, 255)

        font = cv2.FONT_HERSHEY_SIMPLEX

        # Menu completamente fechado
        if self.animation_progress <= 0.0:

            cv2.putText(
                frame,
                "Vectra3D | STANDBY",
                (20, height - 40),
                font,
                0.6,
                cyan,
                1,
                cv2.LINE_AA
            )

            cv2.putText(
                frame,
                "OPEN PALM TO ACTIVATE",
                (20, height - 20),
                font,
                0.4,
                cyan,
                1,
                cv2.LINE_AA
            )

            return frame

        # Escala da animacao
        scale = self.get_animation_scale()

        if scale < 0.03:
            return frame

        cx = self.x
        cy = self.y

        center = (cx, cy)

        # Cor do nucleo
        if self.dragging:

            core_color = purple

        elif self.hovered == "CORE":

            core_color = cyan

        else:

            core_color = blue

        # Aneis centrais
        for radius in (40, 50, 60, 70):

            cv2.circle(
                frame,
                center,
                max(1, int(radius * scale)),
                core_color,
                1,
                cv2.LINE_AA
            )

        # Rotacao baseada no tempo
        elapsed = time.perf_counter() - self.start_time
        angle = (elapsed * 60) % 360

        arc_radius = max(1, int(65 * scale))

        for offset in (0, 180):

            cv2.ellipse(
                frame,
                center,
                (arc_radius, arc_radius),
                angle + offset,
                0,
                90,
                cyan,
                max(1, int(3 * scale)),
                cv2.LINE_AA
            )

        # Texto central
        if scale > 0.4:

            font_scale = 0.6 * scale

            text_size, _ = cv2.getTextSize(
                "Vectra3D",
                font,
                font_scale,
                1
            )

            cv2.putText(
                frame,
                "Vectra3D",
                (
                    cx - text_size[0] // 2,
                    cy + text_size[1] // 2
                ),
                font,
                font_scale,
                cyan,
                1,
                cv2.LINE_AA
            )

        # Botoes externos
        for label, x, y, theta in self.get_button_positions(scale):

            # Conexoes com o nucleo
            cv2.line(
                frame,
                (
                    int(cx + 75 * scale * math.cos(theta)),
                    int(cy + 75 * scale * math.sin(theta))
                ),
                (
                    int(cx + 105 * scale * math.cos(theta)),
                    int(cy + 105 * scale * math.sin(theta))
                ),
                blue,
                1,
                cv2.LINE_AA
            )

            # Cor dos botoes
            if self.pressed_module == label:

                color = white
                thickness = 3

            elif self.hovered == label:

                color = cyan
                thickness = 3

            elif self.selected_module == label:

                color = cyan
                thickness = 2

            else:

                color = purple
                thickness = 2

            # Anel externo
            cv2.circle(
                frame,
                (x, y),
                max(1, int(self.button_radius * scale)),
                color,
                max(1, int(thickness * scale)),
                cv2.LINE_AA
            )

            # Anel interno
            cv2.circle(
                frame,
                (x, y),
                max(1, int((self.button_radius - 5) * scale)),
                color,
                1,
                cv2.LINE_AA
            )

            # Texto dos botoes
            if scale > 0.4:

                font_scale = 0.4 * scale

                text_size, _ = cv2.getTextSize(
                    label,
                    font,
                    font_scale,
                    1
                )

                cv2.putText(
                    frame,
                    label,
                    (
                        x - text_size[0] // 2,
                        y + text_size[1] // 2
                    ),
                    font,
                    font_scale,
                    color,
                    1,
                    cv2.LINE_AA
                )

        return frame