import cv2
import time


class ScreenManager:

    def __init__(self):

        self.active_module = None

        # Controle do gesto de retorno
        self.fist_since = None
        self.hold_time = 0.25
        self.block_fist = False

        # Nomes completos dos modulos
        self.modules = {
            "3D": "3D OBJECTS",
            "DRAW": "AIR CANVAS",
            "SYS": "SYSTEM MONITOR",
            "FILES": "FILE MANAGER",
            "DATA": "DATA VIEWER",
            "APPS": "APPLICATIONS",
            "VISION": "COMPUTER VISION",
            "SET": "SETTINGS"
        }

    def open_module(self, module):

        if module in self.modules:

            self.active_module = module
            self.fist_since = None

            print(f"Modulo aberto: {module}")

    def go_back(self):

        self.active_module = None
        self.fist_since = None

        # Impedir que o mesmo gesto feche o menu
        self.block_fist = True

        print("Retornando ao menu principal")

    def update(self, gesture):

        now = time.perf_counter()

        # Quando estiver dentro de um modulo
        if self.active_module is not None:

            if gesture == "FIST":

                if self.fist_since is None:

                    self.fist_since = now

                elif now - self.fist_since >= self.hold_time:

                    self.go_back()

            else:

                self.fist_since = None

            return None

        # Aguardar a liberacao do gesto de retorno
        if self.block_fist:

            if gesture in ("POINTING", "OPEN_PALM", "PINCH"):

                self.block_fist = False

            else:

                return None

        return gesture

    def draw(self, frame):

        if self.active_module is None:
            return frame

        height, width = frame.shape[:2]

        cyan = (255, 255, 0)
        blue = (255, 120, 40)
        purple = (255, 80, 180)

        font = cv2.FONT_HERSHEY_SIMPLEX

        title = self.modules[self.active_module]

        # Moldura da interface
        cv2.rectangle(
            frame,
            (20, 110),
            (width - 20, height - 55),
            blue,
            1,
            cv2.LINE_AA
        )

        # Titulo do modulo
        cv2.putText(
            frame,
            title,
            (35, 140),
            font,
            0.7,
            cyan,
            2,
            cv2.LINE_AA
        )

        # Linha divisoria
        cv2.line(
            frame,
            (35, 155),
            (width - 35, 155),
            cyan,
            1,
            cv2.LINE_AA
        )

        # Mensagem temporaria
        message = "MODULE INITIALIZED"

        text_size, _ = cv2.getTextSize(
            message, font, 0.6, 1
        )

        cv2.putText(
            frame,
            message,
            (
                (width - text_size[0]) // 2,
                height // 2
            ),
            font,
            0.6,
            purple,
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