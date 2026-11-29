import cv2
import math
import time


class VirtualCursor:

    def __init__(self):

        self.x = 0.0
        self.y = 0.0

        # Configuracoes do filtro adaptativo
        self.min_cutoff = 3.0
        self.beta = 0.025
        self.d_cutoff = 2.0

        # Posicao anterior do indicador
        self.raw_x = 0.0
        self.raw_y = 0.0

        # Velocidade suavizada
        self.velocity_x = 0.0
        self.velocity_y = 0.0

        self.last_time = None

        # Estados do cursor
        self.visible = False
        self.selected = False

        # Estabilizacao da pinca
        self.release_delay = 0.10
        self.release_since = None

    def alpha(self, cutoff, dt):

        tau = 1.0 / (2.0 * math.pi * cutoff)

        return dt / (dt + tau)

    def update(self, hand, gesture, width, height):

        now = time.perf_counter()

        index = hand[8]

        target_x = index.x * width
        target_y = index.y * height

        # Estabilizar a pinca sem congelar o cursor
        pinch = gesture == "PINCH"

        if self.selected and not pinch:

            if self.release_since is None:
                self.release_since = now

            if now - self.release_since < self.release_delay:
                pinch = True
            else:
                self.release_since = None

        else:
            self.release_since = None

        # Verificar se o cursor deve permanecer ativo
        if gesture != "POINTING" and not pinch:
            self.hide()
            return

        # Inicializar a posicao
        if not self.visible or self.last_time is None:

            self.x = target_x
            self.y = target_y

            self.raw_x = target_x
            self.raw_y = target_y

            self.velocity_x = 0.0
            self.velocity_y = 0.0

        else:

            dt = max(now - self.last_time, 0.0001)

            dx = (target_x - self.raw_x) / dt
            dy = (target_y - self.raw_y) / dt

            da = self.alpha(self.d_cutoff, dt)

            self.velocity_x += (
                dx - self.velocity_x
            ) * da

            self.velocity_y += (
                dy - self.velocity_y
            ) * da

            speed = math.hypot(
                self.velocity_x,
                self.velocity_y
            )

            # Resposta mais rapida durante o arraste
            min_cutoff = 5.0 if pinch else self.min_cutoff
            beta = 0.040 if pinch else self.beta

            cutoff = min_cutoff + beta * speed

            smoothing = self.alpha(cutoff, dt)

            self.x += (target_x - self.x) * smoothing
            self.y += (target_y - self.y) * smoothing

        self.raw_x = target_x
        self.raw_y = target_y

        self.last_time = now

        self.visible = True
        self.selected = pinch

        self.release_since = None

        # Verificar se o gesto controla o cursor
        if gesture not in ("POINTING", "PINCH"):
            self.hide()
            return

        # Inicializar o cursor
        if not self.visible or self.last_time is None:

            self.x = target_x
            self.y = target_y

            self.raw_x = target_x
            self.raw_y = target_y

            self.velocity_x = 0.0
            self.velocity_y = 0.0

        else:

            # Tempo entre os frames
            dt = max(now - self.last_time, 0.0001)

            # Calcular a velocidade do indicador
            dx = (target_x - self.raw_x) / dt
            dy = (target_y - self.raw_y) / dt

            # Suavizar a estimativa de velocidade
            da = self.alpha(self.d_cutoff, dt)

            self.velocity_x += (
                dx - self.velocity_x
            ) * da

            self.velocity_y += (
                dy - self.velocity_y
            ) * da

            speed = math.hypot(
                self.velocity_x,
                self.velocity_y
            )

            # Ajustar o filtro conforme a velocidade
            cutoff = self.min_cutoff + self.beta * speed

            # Calcular a suavizacao adaptativa
            smoothing = self.alpha(cutoff, dt)

            # Atualizar a posicao
            self.x += (target_x - self.x) * smoothing
            self.y += (target_y - self.y) * smoothing

        # Atualizar os dados anteriores
        self.raw_x = target_x
        self.raw_y = target_y

        self.last_time = now

        self.visible = True
        self.selected = gesture == "PINCH"

    def draw(self, frame):

        if not self.visible:
            return frame

        center = (int(self.x), int(self.y))

        if self.selected:
            color = (255, 80, 180)
            radius = 12
        else:
            color = (255, 255, 0)
            radius = 18

        cv2.circle(
            frame, center, radius,
            color, 2, cv2.LINE_AA
        )

        cv2.circle(
            frame, center, 4,
            color, -1, cv2.LINE_AA
        )

        cv2.circle(
            frame, center, radius + 6,
            color, 1, cv2.LINE_AA
        )

        return frame

    def hide(self):

        self.visible = False
        self.selected = False

        self.last_time = None
        self.release_since = None

        self.velocity_x = 0.0
        self.velocity_y = 0.0