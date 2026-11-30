import cv2
import math
import time
import numpy as np


class Objects3D:

    def __init__(self):

        # Posicao do objeto
        self.x = None
        self.y = None

        # Configuracoes tridimensionais
        self.scale = 210.0
        self.distance = 4.5

        # Rotacao nos tres eixos
        self.rotation_x = 0.4
        self.rotation_y = 0.6
        self.rotation_z = 0.0

        # Configuracoes da rotacao
        self.rotation_sensitivity = 0.012
        self.rotation_speed = 15.0

        # Referencias iniciais
        self.initial_rotation_x = 0.0
        self.initial_rotation_y = 0.0

        self.initial_center_x = 0.0
        self.initial_center_y = 0.0

        self.last_pair_angle = 0.0
        self.target_rotation_z = 0.0

        # Limites de escala
        self.min_scale = 70.0
        self.max_scale = 380.0

        # Estados de interacao
        self.dragging = False
        self.hovered = False
        self.previous_pinch = True

        self.offset_x = 0
        self.offset_y = 0

        # AUTO: mover ou ampliar pela abertura dos dedos.
        # ROTATE e ROLL continuam disponiveis como opcoes.
        self.mode = "AUTO"
        self.modes = ("AUTO", "ROTATE", "ROLL")
        self.hovered_mode = None
        self.one_action = None
        self.one_last_time = None
        self.one_last_seen = None
        self.one_last_palm = None
        self.one_release_since = None
        self.one_start = (0.0, 0.0)
        self.one_rotation = (0.0, 0.0, 0.0)
        self.one_scale = self.scale
        self.one_aperture = 0.0
        self.one_palm_size = 1.0
        self.one_zoom_gain = 2.8
        self.one_zoom_deadzone = 0.08
        self.one_move_deadzone = 0.12
        self.one_release_aperture = 1.05
        self.one_release_delay = 0.10
        self.one_loss_delay = 0.12
        self.one_filtered_aperture = 0.0
        self.one_filtered_palm = (0.0, 0.0)
        self.one_pinches_blocked = True

        # Controle do zoom
        self.zooming = False
        self.zoom_blocked = True

        self.initial_distance = 0.0
        self.initial_scale = self.scale

        # Suavizacao do zoom
        self.zoom_speed = 18.0
        self.last_zoom_time = None

        # Estabilizacao das duas pincas
        self.zoom_release_delay = 0.12
        self.last_zoom_seen = None

        # Vertices do cubo
        self.vertices = [
            (-1, -1, -1),
            (1, -1, -1),
            (1, 1, -1),
            (-1, 1, -1),

            (-1, -1, 1),
            (1, -1, 1),
            (1, 1, 1),
            (-1, 1, 1)
        ]

        # Arestas do cubo
        self.edges = [
            (0, 1), (1, 2),
            (2, 3), (3, 0),

            (4, 5), (5, 6),
            (6, 7), (7, 4),

            (0, 4), (1, 5),
            (2, 6), (3, 7)
        ]

        # Faces com vertices em ordem externa
        self.faces = [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (3, 7, 6, 2),
            (0, 4, 7, 3),
            (1, 2, 6, 5)
        ]

        # Luz direcional vinda de cima e da esquerda
        self.light_direction = np.array([-0.4, -0.6, 1.0])
        self.light_direction /= np.linalg.norm(self.light_direction)

    def initialize_position(self, width, height):

        if self.x is None:

            self.x = width / 2
            self.y = height / 2

    def rotate_vertex(self, vertex):

        x, y, z = vertex

        # Rotacao no eixo Y
        cos_y = math.cos(self.rotation_y)
        sin_y = math.sin(self.rotation_y)

        rx = x * cos_y + z * sin_y
        rz = -x * sin_y + z * cos_y

        # Rotacao no eixo X
        cos_x = math.cos(self.rotation_x)
        sin_x = math.sin(self.rotation_x)

        ry = y * cos_x - rz * sin_x
        rz = y * sin_x + rz * cos_x

        # Rotacao no eixo Z
        cos_z = math.cos(self.rotation_z)
        sin_z = math.sin(self.rotation_z)

        final_x = rx * cos_z - ry * sin_z
        final_y = rx * sin_z + ry * cos_z

        return final_x, final_y, rz

    def project_rotated(self, vertex):
        x, y, z = vertex
        factor = self.scale / (self.distance - z)
        return int(self.x + x * factor), int(self.y + y * factor)

    def project(self, vertex):
        return self.project_rotated(self.rotate_vertex(vertex))

    def draw_solid(self, frame, color):
        # Rotacionar e projetar cada vertice apenas uma vez
        vertices = np.array([
            self.rotate_vertex(v) for v in self.vertices
        ])
        points = np.array([
            self.project_rotated(v) for v in vertices
        ], dtype=np.int32)

        camera = np.array([0.0, 0.0, self.distance])
        visible_faces = []

        for face in self.faces:
            indices = list(face)
            verts = vertices[indices]
            center = verts.mean(axis=0)

            # Normal externa da face
            normal = np.cross(verts[1] - verts[0], verts[2] - verts[0])
            normal /= np.linalg.norm(normal)

            # Descartar faces voltadas para longe da camera
            if np.dot(normal, camera - center) <= 0:
                continue

            # Iluminacao difusa com luz ambiente
            diffuse = max(0.0, float(np.dot(normal, self.light_direction)))
            brightness = 0.28 + 0.60 * diffuse
            shade = tuple(int(channel * brightness) for channel in color)

            visible_faces.append((center[2], points[indices], shade))

        # Desenhar do fundo para a frente
        for _, polygon, shade in sorted(visible_faces, key=lambda item: item[0]):
            cv2.fillConvexPoly(frame, polygon, shade, cv2.LINE_AA)
            cv2.polylines(frame, [polygon], True, color, 2, cv2.LINE_AA)

        return frame

    def cancel_interaction(self):

        self.dragging = False
        self.hovered = False
        self.hovered_mode = None
        self.reset_one_hand()
        self.one_pinches_blocked = True

        self.zooming = False
        self.zoom_blocked = True
        self.last_zoom_time = None
        self.last_zoom_seen = None

        self.previous_pinch = True

    def is_over_object(self, x, y):

        points = [
            self.project(vertex)
            for vertex in self.vertices
        ]

        xs = [point[0] for point in points]
        ys = [point[1] for point in points]

        hit_margin = 25

        return (
            min(xs) - hit_margin <= x <= max(xs) + hit_margin
            and
            min(ys) - hit_margin <= y <= max(ys) + hit_margin
        )

    def keep_inside(self, width, height):

        # Ajustar os limites conforme o tamanho do cubo
        margin = min(
            self.scale * 0.5 + 8,
            width / 2,
            height / 2
        )

        self.x = max(
            margin,
            min(width - margin, self.x)
        )

        self.y = max(
            margin,
            min(height - margin, self.y)
        )

    def get_pinch_positions(self, hands_data, width, height):

        positions = []

        for hand, gesture in hands_data:

            if gesture == "PINCH":

                thumb = hand[4]
                index = hand[8]

                # Centro entre polegar e indicador
                x = (thumb.x + index.x) / 2 * width
                y = (thumb.y + index.y) / 2 * height

                positions.append((x, y))

        return positions

    def start_rotation(self, x1, y1, x2, y2):

        # Armazenar a orientacao atual
        self.initial_rotation_x = self.rotation_x
        self.initial_rotation_y = self.rotation_y
        self.target_rotation_z = self.rotation_z

        # Centro e angulo iniciais entre as maos
        self.initial_center_x = (x1 + x2) / 2
        self.initial_center_y = (y1 + y2) / 2
        self.last_pair_angle = math.atan2(y2 - y1, x2 - x1)

    def update_rotation(self, x1, y1, x2, y2, dt):

        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2

        dx = center_x - self.initial_center_x
        dy = center_y - self.initial_center_y

        # Zona morta para pequenos tremores
        deadzone = 4.0
        dx = math.copysign(max(0.0, abs(dx) - deadzone), dx)
        dy = math.copysign(max(0.0, abs(dy) - deadzone), dy)

        target_x = self.initial_rotation_x + dy * self.rotation_sensitivity
        target_y = self.initial_rotation_y + dx * self.rotation_sensitivity

        # Giro frontal, tolerando mudancas na ordem das maos
        if math.hypot(x2 - x1, y2 - y1) >= 25:

            current_angle = math.atan2(y2 - y1, x2 - x1)
            difference = current_angle - self.last_pair_angle

            delta_angle = 0.5 * math.atan2(
                math.sin(2 * difference),
                math.cos(2 * difference)
            )

            self.target_rotation_z += delta_angle
            self.last_pair_angle = current_angle

        # Suavizacao baseada no tempo
        smoothing = 1 - math.exp(-self.rotation_speed * dt)

        self.rotation_x += (target_x - self.rotation_x) * smoothing
        self.rotation_y += (target_y - self.rotation_y) * smoothing
        self.rotation_z += (self.target_rotation_z - self.rotation_z) * smoothing

    def mode_buttons(self, width):
        gap = 8
        button_width = min(95, (width - 40 - 2 * gap) // 3)
        return [
            (mode, 20 + i * (button_width + gap), 126,
             button_width, 28)
            for i, mode in enumerate(self.modes)
        ]

    def mode_at(self, x, y, width):
        for mode, bx, by, bw, bh in self.mode_buttons(width):
            if bx <= x <= bx + bw and by <= y <= by + bh:
                return mode
        return None

    def hand_geometry(self, hand, width, height):
        def point(i):
            return hand[i].x * width, hand[i].y * height

        thumb, index = point(4), point(8)
        wrist, middle = point(0), point(9)
        palm_points = [point(i) for i in (0, 5, 9, 13, 17)]
        palm = tuple(sum(p[j] for p in palm_points) / 5 for j in (0, 1))
        palm_size = math.dist(wrist, middle)
        if palm_size < 12:
            return None
        aperture = math.dist(thumb, index) / palm_size
        pinch_center = tuple((thumb[j] + index[j]) / 2 for j in (0, 1))
        return palm, palm_size, aperture, pinch_center

    def reset_one_hand(self):
        self.dragging = False
        self.one_action = None
        self.one_last_time = None
        self.one_last_seen = None
        self.one_last_palm = None
        self.one_release_since = None

    def start_one_hand(self, geometry, now):
        palm, palm_size, aperture, _ = geometry
        self.dragging = True
        self.one_action = None if self.mode == "AUTO" else self.mode
        self.one_start = palm
        self.one_filtered_palm = palm
        self.one_last_palm = palm
        self.offset_x = self.x - palm[0]
        self.offset_y = self.y - palm[1]
        self.one_rotation = (self.rotation_x, self.rotation_y, self.rotation_z)
        self.one_scale = self.scale
        self.one_aperture = aperture
        self.one_filtered_aperture = aperture
        self.one_palm_size = palm_size
        self.one_last_time = now
        self.one_last_seen = now
        self.one_release_since = None

    def update_one_hand(self, geometry, width, height, now):
        palm, _, aperture, _ = geometry
        dt = max(0.0, min(now - self.one_last_time, 0.1))
        self.one_last_time = now
        self.one_last_seen = now
        self.one_last_palm = palm
        alpha = 1 - math.exp(-22.0 * dt)
        self.one_filtered_palm = tuple(
            old + (new - old) * alpha
            for old, new in zip(self.one_filtered_palm, palm)
        )
        self.one_filtered_aperture += (aperture - self.one_filtered_aperture) * alpha
        px, py = self.one_filtered_palm
        dx, dy = px - self.one_start[0], py - self.one_start[1]
        da = self.one_filtered_aperture - self.one_aperture

        # O primeiro movimento intencional define a acao ate soltar.
        if self.one_action is None:
            move_score = math.hypot(dx, dy) / max(7.0, self.one_move_deadzone * self.one_palm_size)
            zoom_score = abs(da) / self.one_zoom_deadzone
            if max(move_score, zoom_score) < 1.0:
                return
            self.one_action = "ZOOM" if zoom_score > move_score else "MOVE"

        alpha = 1 - math.exp(-self.rotation_speed * dt)
        if self.one_action == "MOVE":
            self.x = px + self.offset_x
            self.y = py + self.offset_y
        elif self.one_action == "ZOOM":
            # Exponencial evita divisao por zero em uma pinca fechada.
            effective = math.copysign(max(0.0, abs(da) - self.one_zoom_deadzone), da)
            exponent = max(-3.0, min(3.0, effective * self.one_zoom_gain))
            target = self.one_scale * math.exp(exponent)
            target = max(self.min_scale, min(self.max_scale, target))
            alpha = 1 - math.exp(-self.zoom_speed * dt)
            self.scale += (target - self.scale) * alpha
        elif self.one_action == "ROTATE":
            rx, ry, _ = self.one_rotation
            self.rotation_x += (rx + dy * self.rotation_sensitivity - self.rotation_x) * alpha
            self.rotation_y += (ry + dx * self.rotation_sensitivity - self.rotation_y) * alpha
        elif self.one_action == "ROLL":
            target = self.one_rotation[2] + dx * self.rotation_sensitivity
            self.rotation_z += (target - self.rotation_z) * alpha
        self.keep_inside(width, height)

    def update_single(self, cursor, width, height, hands_data, now):
        candidates = []
        for hand, gesture in hands_data:
            geometry = self.hand_geometry(hand, width, height)
            if geometry is not None:
                candidates.append((geometry, gesture))

        # Nao depende de cursor.visible durante uma pinca aberta.
        if self.dragging:
            if not candidates:
                if now - self.one_last_seen >= self.one_loss_delay:
                    self.reset_one_hand()
                    self.one_pinches_blocked = True
                return
            geometry, gesture = min(candidates, key=lambda c: math.dist(c[0][0], self.one_last_palm))
            palm, size, aperture, _ = geometry
            if math.dist(palm, self.one_last_palm) > max(75.0, 1.7 * size):
                if now - self.one_last_seen >= self.one_loss_delay:
                    self.reset_one_hand()
                    self.one_pinches_blocked = True
                return

            # Abrir toda a mao ou afastar bastante os dedos libera o objeto.
            release = gesture in ("OPEN_PALM", "FIST") or aperture >= self.one_release_aperture
            if release:
                if self.one_release_since is None:
                    self.one_release_since = now
                if now - self.one_release_since >= self.one_release_delay:
                    self.reset_one_hand()
                    self.one_pinches_blocked = True
                else:
                    self.one_last_seen = now
                return
            self.one_release_since = None
            self.update_one_hand(geometry, width, height, now)
            return

        pinches = [(g, label) for g, label in candidates if label == "PINCH"]
        if not pinches:
            self.one_pinches_blocked = False
        self.hovered_mode = None
        self.hovered = False
        if cursor.visible:
            self.hovered_mode = self.mode_at(cursor.x, cursor.y, width)
            self.hovered = self.hovered_mode is None and self.is_over_object(cursor.x, cursor.y)
        if self.one_pinches_blocked or not pinches:
            return
        # Apenas uma nova pinca pode selecionar um controle ou agarrar.
        self.one_pinches_blocked = True
        geometry, _ = pinches[0]
        _, _, _, center = geometry
        mode = self.mode_at(*center, width)
        if mode is not None:
            self.mode = mode
            return
        if self.is_over_object(*center) or (cursor.visible and self.hovered):
            self.start_one_hand(geometry, now)

    def draw_modes(self, frame):
        width = frame.shape[1]
        font = cv2.FONT_HERSHEY_SIMPLEX
        for mode, x, y, w, h in self.mode_buttons(width):
            active = mode == self.mode
            hovered = mode == self.hovered_mode
            color = (255, 255, 0) if active else (255, 80, 180)
            if hovered:
                color = (255, 255, 255)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (25, 20, 20), -1)
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2 if active else 1, cv2.LINE_AA)
            size, _ = cv2.getTextSize(mode, font, 0.42, 1)
            cv2.putText(frame, mode, (x + (w - size[0]) // 2, y + (h + size[1]) // 2), font, 0.42, color, 1, cv2.LINE_AA)

    def update(self, cursor, width, height, hands_data):

        self.initialize_position(width, height)

        now = time.perf_counter()

        pinch_positions = self.get_pinch_positions(
            hands_data, width, height
        )

        # Liberar o zoom apos uma nova interacao
        if len(pinch_positions) < 2:

            self.zoom_blocked = False

        # Verificar se existem duas pincas
        if len(pinch_positions) == 2:

            x1, y1 = pinch_positions[0]
            x2, y2 = pinch_positions[1]

            current_distance = math.hypot(
                x2 - x1,
                y2 - y1
            )

            # Centro entre as duas maos
            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2

            # Verificar proximidade com o objeto
            near_object = (
                self.is_over_object(x1, y1)
                or self.is_over_object(x2, y2)
                or self.is_over_object(center_x, center_y)
                or self.dragging
            )

            # Iniciar o zoom
            if (
                not self.zooming
                and not self.zoom_blocked
                and near_object
                and current_distance >= 25
            ):

                self.zooming = True
                self.reset_one_hand()
                self.hovered_mode = None

                self.initial_distance = current_distance
                self.initial_scale = self.scale

                self.last_zoom_time = now
                self.last_zoom_seen = now

                self.start_rotation(x1, y1, x2, y2)

            # Atualizar a escala
            if self.zooming:

                ratio = (
                    current_distance
                    / self.initial_distance
                )

                target_scale = (
                    self.initial_scale * ratio
                )

                # Limitar o tamanho
                target_scale = max(
                    self.min_scale,
                    min(self.max_scale, target_scale)
                )

                # Suavizacao baseada no tempo
                dt = min(
                    now - self.last_zoom_time,
                    0.1
                )

                smoothing = (
                    1 - math.exp(-self.zoom_speed * dt)
                )

                self.scale += (
                    target_scale - self.scale
                ) * smoothing

                # Atualizar a rotacao tridimensional
                self.update_rotation(x1, y1, x2, y2, dt)

                self.last_zoom_time = now
                self.last_zoom_seen = now

                self.keep_inside(width, height)

                self.previous_pinch = True
                self.one_pinches_blocked = True

                return

        # Finalizar o zoom
        if self.zooming:

            # Tolerar pequenas falhas de reconhecimento
            if (
                now - self.last_zoom_seen
                < self.zoom_release_delay
            ):

                return

            self.zooming = False
            self.reset_one_hand()
            self.one_pinches_blocked = True

            self.last_zoom_time = None
            self.last_zoom_seen = None

            # Evitar arraste involuntario
            self.previous_pinch = True

            return

        # Interacao com uma mao (pinca com abertura variavel)
        self.update_single(cursor, width, height, hands_data, now)

    def draw(self, frame):

        height, width = frame.shape[:2]

        self.initialize_position(width, height)

        cyan = (255, 255, 0)
        purple = (255, 80, 180)
        white = (255, 255, 255)

        font = cv2.FONT_HERSHEY_SIMPLEX

        # Cor conforme o estado
        if self.zooming or self.dragging:

            color = purple

        elif self.hovered:

            color = white

        else:

            color = cyan

        # Desenhar as faces solidas com iluminacao
        frame = self.draw_solid(frame, color)

        # Titulo sem linha divisoria
        cv2.putText(
            frame,
            "VECTRA3D | OBJECTS",
            (20, 110),
            font,
            0.65,
            cyan,
            2,
            cv2.LINE_AA
        )

        # Controles opcionais de rotacao; AUTO nao exige escolher zoom/move.
        self.draw_modes(frame)

        # Estado do objeto
        if self.zooming:

            status = "TRANSFORMING"

        elif self.dragging:

            status = {
                "MOVE": "GRABBED", "ROTATE": "ROTATING",
                "ZOOM": "SCALING", "ROLL": "ROLLING"
            }.get(self.one_action, "GRABBED")

        else:

            status = "AVAILABLE"

        # Exibir identificacao
        cv2.putText(
            frame,
            "OBJECT: CUBE_001",
            (20, height - 85),
            font,
            0.5,
            cyan,
            1,
            cv2.LINE_AA
        )

        # Exibir escala
        cv2.putText(
            frame,
            f"SCALE: {self.scale / 210:.2f}x",
            (20, height - 65),
            font,
            0.5,
            cyan,
            1,
            cv2.LINE_AA
        )

        # Exibir estado
        cv2.putText(
            frame,
            f"STATUS: {status}",
            (20, height - 45),
            font,
            0.5,
            color,
            1,
            cv2.LINE_AA
        )

        # Instrucao de retorno
        cv2.putText(
            frame,
            "FIST TO RETURN",
            (20, height - 20),
            font,
            0.5,
            cyan,
            1,
            cv2.LINE_AA
        )

        return frame
