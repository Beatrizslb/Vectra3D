import math


class GestureRecognizer:

    def __init__(self):

        self.pinch_threshold = 0.25
        self.finger_threshold = 160

    def distance(self, point1, point2, width, height):

        dx = (point2.x - point1.x) * width
        dy = (point2.y - point1.y) * height

        return math.hypot(dx, dy)

    def angle(self, a, b, c, width, height):

        v1 = (
            (a.x - b.x) * width,
            (a.y - b.y) * height
        )

        v2 = (
            (c.x - b.x) * width,
            (c.y - b.y) * height
        )

        dot = v1[0] * v2[0] + v1[1] * v2[1]

        norm1 = math.hypot(*v1)
        norm2 = math.hypot(*v2)

        if norm1 == 0 or norm2 == 0:
            return 0

        cosine = dot / (norm1 * norm2)

        cosine = max(-1, min(1, cosine))

        return math.degrees(math.acos(cosine))

    def fingers_state(self, hand, width, height):

        fingers = [
            (5, 6, 7, 8),
            (9, 10, 11, 12),
            (13, 14, 15, 16),
            (17, 18, 19, 20)
        ]

        states = []

        for a, b, c, d in fingers:

            angle1 = self.angle(
                hand[a], hand[b], hand[c],
                width, height
            )

            angle2 = self.angle(
                hand[b], hand[c], hand[d],
                width, height
            )

            extended = (
                angle1 > self.finger_threshold
                and angle2 > self.finger_threshold
            )

            states.append(extended)

        return states

    def recognize(self, hand, width, height):

        pinch_distance = self.distance(
            hand[4], hand[8], width, height
        )

        hand_size = self.distance(
            hand[0], hand[9], width, height
        )

        if hand_size == 0:
            return "NONE"

        normalized_distance = pinch_distance / hand_size

        fingers = self.fingers_state(
            hand, width, height
        )

        if normalized_distance < self.pinch_threshold:
            return "PINCH"

        if fingers == [True, True, True, True]:
            return "OPEN_PALM"

        if fingers == [False, False, False, False]:
            return "FIST"

        if fingers == [True, False, False, False]:
            return "POINTING"

        return "NONE"