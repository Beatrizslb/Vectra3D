import cv2
import mediapipe as mp
import time
from pathlib import Path

HAND_CONNECTIONS = [
    # Polegar
    (0, 1), (1, 2), (2, 3), (3, 4),

    # Indicador
    (0, 5), (5, 6), (6, 7), (7, 8),

    # Dedo médio
    (5, 9), (9, 10), (10, 11), (11, 12),

    # Anelar
    (9, 13), (13, 14), (14, 15), (15, 16),

    # Mindinho
    (13, 17), (17, 18), (18, 19), (19, 20),

    # Fechamento da palma
    (0, 17)
]


class HandTracker:

    def __init__(self):

        model_path = (
            Path(__file__).parent
            / "models"
            / "hand_landmarker.task"
        )

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(model_path)
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.75,
            min_hand_presence_confidence=0.80,
            min_tracking_confidence=0.50
        )

        self.detector = (
            mp.tasks.vision.HandLandmarker.create_from_options(options)
        )

    def detect(self, frame):

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        timestamp = time.monotonic_ns() // 1_000_000

        result = self.detector.detect_for_video(
            mp_image,
            timestamp
        )

        return result

    def draw(self, frame, result):

        height, width = frame.shape[:2]

        for hand in result.hand_landmarks:

            points = []

            # Converter coordenadas em pixels
            for landmark in hand:

                x = int(landmark.x * width)
                y = int(landmark.y * height)

                points.append((x, y))

            # Desenhar as conexoes
            for start, end in HAND_CONNECTIONS:

                cv2.line(
                    frame,
                    points[start],
                    points[end],
                    (255, 150, 0),
                    2,
                    cv2.LINE_AA
                )

            # Desenhar as articulacoes
            for point in points:

                cv2.circle(
                    frame,
                    point,
                    7,
                    (180, 80, 0),
                    2,
                    cv2.LINE_AA
                )

                cv2.circle(
                    frame,
                    point,
                    3,
                    (255, 255, 180),
                    -1,
                    cv2.LINE_AA
                )

        return frame

    def close(self):

        self.detector.close()