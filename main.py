import pygame
import sys
import cv2
import mediapipe as mp



pygame.init()

WIDTH = 1200
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("AI Gesture Drone Simulator")

clock = pygame.time.Clock()


drone_x = WIDTH // 2
drone_y = HEIGHT // 2

trail_points = []



mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)



BLACK = (0, 0, 0)

PINK = (255, 20, 147)

DARK_PINK = (120, 0, 60)

WHITE = (255, 255, 255)



font = pygame.font.SysFont("Arial", 30)

big_font = pygame.font.SysFont("Arial", 45)

def count_fingers(hand_landmarks):

    tips = [4, 8, 12, 16, 20]

    fingers = 0


    if hand_landmarks.landmark[tips[0]].x < hand_landmarks.landmark[tips[0] - 1].x:
        fingers += 1

    
    for tip in tips[1:]:

        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers += 1

    return fingers


def draw_grid():

    for x in range(0, WIDTH, 40):

        pygame.draw.line(
            screen,
            DARK_PINK,
            (x, 0),
            (x, HEIGHT)
        )

    for y in range(0, HEIGHT, 40):

        pygame.draw.line(
            screen,
            DARK_PINK,
            (0, y),
            (WIDTH, y)
        )


radar_angle = 0

def draw_radar():

    global radar_angle

    radar_x = WIDTH - 140
    radar_y = 140

    pygame.draw.circle(screen, PINK, (radar_x, radar_y), 80, 2)

    end_x = radar_x + 70 * \
        pygame.math.Vector2(1, 0).rotate(radar_angle).x

    end_y = radar_y + 70 * \
        pygame.math.Vector2(1, 0).rotate(radar_angle).y

    pygame.draw.line(
        screen,
        PINK,
        (radar_x, radar_y),
        (end_x, end_y),
        3
    )

    radar_angle += 2


while True:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            cap.release()

            cv2.destroyAllWindows()

            pygame.quit()

            sys.exit()

    success, frame = cap.read()

    fingers = 0

    direction = "HOVER"

    if success:

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        result = hands.process(rgb)

        if result.multi_hand_landmarks:

            for hand_landmarks in result.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                fingers = count_fingers(hand_landmarks)

      

        if fingers == 1:

            drone_x += 6

            direction = "RIGHT →"

        elif fingers == 2:

            drone_x -= 6

            direction = "LEFT ←"

        elif fingers == 3:

            drone_y -= 6

            direction = "UP ↑"

        elif fingers == 4:

            drone_y += 6

            direction = "DOWN ↓"

        elif fingers == 5:

            direction = "HOVER"

    drone_x = max(0, min(WIDTH - 80, drone_x))

    drone_y = max(0, min(HEIGHT - 40, drone_y))


    trail_points.append((drone_x + 40, drone_y + 20))

    if len(trail_points) > 25:
        trail_points.pop(0)

    screen.fill(BLACK)

    draw_grid()

    
    for i, point in enumerate(trail_points):

        alpha_size = int(i * 0.6)

        pygame.draw.circle(
            screen,
            PINK,
            point,
            alpha_size
        )

   
    pygame.draw.rect(
        screen,
        PINK,
        (drone_x, drone_y, 80, 40),
        border_radius=10
    )

    pygame.draw.circle(
        screen,
        WHITE,
        (drone_x + 40, drone_y + 20),
        6
    )

    title = big_font.render(
        "AI GESTURE DRONE",
        True,
        PINK
    )

    direction_text = font.render(
        f"Direction: {direction}",
        True,
        WHITE
    )

    finger_text = font.render(
        f"Fingers: {fingers}",
        True,
        PINK
    )

    screen.blit(title, (30, 20))

    screen.blit(direction_text, (30, 90))

    screen.blit(finger_text, (30, 130))

    draw_radar()

    if success:

        small_cam = cv2.resize(frame, (320, 240))

        small_cam = cv2.cvtColor(small_cam, cv2.COLOR_BGR2RGB)

        small_cam = pygame.surfarray.make_surface(
            small_cam.swapaxes(0, 1)
        )

        screen.blit(
            small_cam,
            (WIDTH - 350, HEIGHT - 270)
        )

        pygame.draw.rect(
            screen,
            PINK,
            (WIDTH - 350, HEIGHT - 270, 320, 240),
            3
        )


    pygame.display.update()

    clock.tick(60)