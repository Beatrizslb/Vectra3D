import cv2
import math


class VirtualButton:

    def __init__(self, label, radius=45):

        self.label = label
        self.radius = radius

        # Posicao do botao
        self.x = None
        self.y = None

        # Estados de interacao
        self.hovered = False
        self.pressed = False
        self.previous_pinch = False

        # Controle de movimentacao
        self.dragging = False
        self.moved = False

        # Deslocamento entre cursor e botao
        self.offset_x = 0
        self.offset_y = 0

        # Posicao inicial da pinca
        self.start_x = 0
        self.start_y = 0

        # Tolerancia para diferenciar clique e arraste
        self.drag_threshold = 10

    def update(self, cursor, width, height):

        # Centralizar o botao inicialmente
        if self.x is None:
            self.x = width // 2
            self.y = height // 2

        # Calcular distancia entre cursor e botao
        distance = math.hypot(
            cursor.x - self.x,
            cursor.y - self.y
        )

        # Verificar se o cursor esta sobre o botao
        self.hovered = (
            cursor.visible
            and distance <= self.radius
        )

        # Verificar se a pinca esta ativa
        pinch = cursor.visible and cursor.selected

        clicked = False

        # Agarrar o botao
        if self.hovered and pinch and not self.previous_pinch:

            self.dragging = True
            self.moved = False

            self.start_x = cursor.x
            self.start_y = cursor.y

            self.offset_x = self.x - cursor.x
            self.offset_y = self.y - cursor.y

        # Movimentar enquanto a pinca estiver ativa
        if self.dragging and pinch:

            movement = math.hypot(
                cursor.x - self.start_x,
                cursor.y - self.start_y
            )

            if movement > self.drag_threshold:
                self.moved = True

            if self.moved:

                self.x = int(cursor.x + self.offset_x)
                self.y = int(cursor.y + self.offset_y)

                # Impedir que o botao saia da tela
                margin = self.radius + 8

                self.x = max(
                    margin,
                    min(width - margin, self.x)
                )

                self.y = max(
                    margin,
                    min(height - margin, self.y)
                )

        # Soltar o botao
        elif self.dragging:

            # Registrar clique apenas se nao houve arraste
            if not self.moved and self.hovered:
                clicked = True

            self.dragging = False

        # Atualizar estados
        self.pressed = self.dragging and pinch
        self.previous_pinch = pinch

        return clicked

    def draw(self, frame):

        if self.x is None or self.y is None:
            return frame

        center = (self.x, self.y)

        # Definir a cor conforme o estado
        if self.pressed:

            color = (255, 80, 180)
            thickness = 4

        elif self.hovered:

            color = (255, 255, 0)
            thickness = 3

        else:

            color = (255, 120, 40)
            thickness = 2

        # Anel externo
        cv2.circle(
            frame,
            center,
            self.radius + 8,
            color,
            1,
            cv2.LINE_AA
        )

        # Circulo principal
        cv2.circle(
            frame,
            center,
            self.radius,
            color,
            thickness,
            cv2.LINE_AA
        )

        # Circulo interno
        cv2.circle(
            frame,
            center,
            self.radius - 8,
            color,
            1,
            cv2.LINE_AA
        )

        # Configurar o texto
        font = cv2.FONT_HERSHEY_SIMPLEX

        text_size, _ = cv2.getTextSize(
            self.label,
            font,
            0.6,
            2
        )

        # Centralizar o texto dentro do botao
        text_x = self.x - text_size[0] // 2
        text_y = self.y + text_size[1] // 2

        # Desenhar o texto
        cv2.putText(
            frame,
            self.label,
            (text_x, text_y),
            font,
            0.6,
            color,
            2,
            cv2.LINE_AA
        )

        return frame