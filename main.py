import cv2
import time

from hand_tracking import HandTracker
from gesture_recognition import GestureRecognizer
from virtual_cursor import VirtualCursor
from radial_menu import RadialMenu
from screen_manager import ScreenManager
from modules.objects_3d import Objects3D

# Inicializar os componentes
tracker = HandTracker()
recognizer = GestureRecognizer()
cursor = VirtualCursor()
menu = RadialMenu()
screen = ScreenManager()
objects_3d = Objects3D()

# Configurar a webcam
camera = cv2.VideoCapture(0)

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
camera.set(cv2.CAP_PROP_FPS, 30)

# Controle de FPS
previous_time = time.perf_counter()
fps = 0.0

try:

    if not camera.isOpened():
        print("Erro ao acessar a webcam.")

    else:

        while True:

            # Capturar a imagem
            sucesso, frame = camera.read()

            if not sucesso:
                break

            # Espelhar a imagem
            frame = cv2.flip(frame, 1)

            # Detectar as maos
            result = tracker.detect(frame)

            # Desenhar as articulacoes
            frame = tracker.draw(frame, result)

            height, width = frame.shape[:2]

            control_gesture = None
            hands_data = []

            # Reconhecer os gestos
            for i, hand in enumerate(result.hand_landmarks):

                gesture = recognizer.recognize(
                    hand, width, height
                )
                hands_data.append((hand, gesture))

                cv2.putText(
                    frame,
                    f"Hand {i + 1}: {gesture}",
                    (20, 40 + i * 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 0),
                    2
                )

                # Primeira mao controla o cursor
                if i == 0:

                    control_gesture = gesture

                cursor.update(
                    hand, gesture, width, height
                )

            # Ocultar cursor quando nao houver maos
            if not result.hand_landmarks:
                cursor.hide()

            # Atualizar o gerenciador de telas
            menu_gesture = screen.update(control_gesture)

            # Atualizar a animacao do menu
            menu.update_visibility(menu_gesture)

            # Interagir com o menu principal
            if screen.active_module is None:

                selected = menu.update(
                    cursor, width, height
                )

                if selected is not None:

                    screen.open_module(selected)

            # Desenhar a tela correspondente
            # Cancelar interacoes fora do modulo 3D
            if screen.active_module != "3D":
                objects_3d.cancel_interaction()

            # Desenhar a tela correspondente
            if screen.active_module is None:

                frame = menu.draw(frame)

            elif screen.active_module == "3D":

                objects_3d.update(
                    cursor,
                    width,
                    height,
                    hands_data
                )

                frame = objects_3d.draw(frame)

            else:

                frame = screen.draw(frame)

            frame = cursor.draw(frame)

            # Calcular FPS
            current_time = time.perf_counter()

            delta_time = current_time - previous_time
            previous_time = current_time

            if delta_time > 0:
                fps = 0.9 * fps + 0.1 * (1 / delta_time)

            # Exibir FPS
            cv2.putText(
                frame,
                f"FPS: {fps:.1f}",
                (width - 160, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
                cv2.LINE_AA
            )

            # Exibir a interface
            cv2.imshow("Vectra3D", frame)

            # Encerrar ao pressionar Q
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

finally:

    camera.release()
    tracker.close()
    cv2.destroyAllWindows()