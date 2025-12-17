import pygame
import math

pygame.init()

# -------------------- WINDOW --------------------
WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Braitenberg Vehicles – WORKING 3a / 3b / 3c")
clock = pygame.time.Clock()

# -------------------- COLORS --------------------
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
RED = (255, 80, 80)
BLUE = (80, 80, 255)
ORANGE = (255, 165, 0)

# -------------------- STIMULUS --------------------
class Stimulus:
    def __init__(self, pos, color, label):
        self.pos = pygame.math.Vector2(pos)
        self.color = color
        self.label = label
        self.radius = 50

    def draw(self):
        pygame.draw.circle(screen, self.color, self.pos, self.radius)

# -------------------- VEHICLE --------------------
class Vehicle:
    def __init__(self, pos, behavior, color):
        self.pos = pygame.math.Vector2(pos)
        self.angle = 0
        self.behavior = behavior
        self.color = color

        self.radius = 12
        self.sensor_dist = 20
        self.base_speed = 2

    # two sensors
    def sensor(self, offset):
        return self.pos + pygame.math.Vector2(0, -self.sensor_dist).rotate(self.angle + offset)

    def draw(self):
        pygame.draw.circle(screen, self.color, self.pos, self.radius)
        pygame.draw.circle(screen, GREEN, self.sensor(-30), 4)
        pygame.draw.circle(screen, GREEN, self.sensor(30), 4)

    # ---------------- TYPE 3a / 3b ----------------
    def move_3(self, stimulus, crossed):
        L = self.sensor(-30)
        R = self.sensor(30)

        dL = L.distance_to(stimulus.pos)
        dR = R.distance_to(stimulus.pos)

        # stimulus strength (inverse square)
        sL = 1 / (dL + 1)
        sR = 1 / (dR + 1)

        # wheel speeds (THIS IS THE KEY FIX)
        if crossed:
            left_wheel  = self.base_speed - sR * 8
            right_wheel = self.base_speed - sL * 8
        else:
            left_wheel  = self.base_speed - sL * 8
            right_wheel = self.base_speed - sR * 8

        # turning emerges from wheel difference
        turn = right_wheel - left_wheel
        self.angle += turn * 15

        speed = max(0.2, (left_wheel + right_wheel) / 2)
        self.pos += pygame.math.Vector2(0, -1).rotate(self.angle) * speed

    # ---------------- TYPE 3c ----------------
    def move_3c(self, stimuli):
        force = pygame.math.Vector2(0, 0)

        for stim in stimuli:
            vec = stim.pos - self.pos
            dist = max(vec.length(), 1)
            vec.normalize_ip()

            strength = 1 / dist

            if stim.label in ["Oxygen", "Organic"]:
                force += vec * strength * 3
            else:
                force -= vec * strength * 3

        if force.length() > 0.01:
            self.angle = force.angle_to(pygame.math.Vector2(0, -1))
            self.pos += force.normalize() * 2

    def move(self, stimuli):
        if self.behavior == "3a":
            self.move_3(stimuli[0], crossed=False)
        elif self.behavior == "3b":
            self.move_3(stimuli[0], crossed=True)
        elif self.behavior == "3c":
            self.move_3c(stimuli)

# -------------------- SETUP --------------------
stimuli = [
    Stimulus((200, 200), YELLOW, "Light"),
    Stimulus((600, 200), RED, "Heat"),
    Stimulus((200, 600), BLUE, "Oxygen"),
    Stimulus((600, 600), ORANGE, "Organic"),
]

vehicles = [
    Vehicle((100, 400), "3a", (0, 255, 255)),
    Vehicle((400, 700), "3b", (255, 0, 255)),
    Vehicle((700, 400), "3c", WHITE),
]

# -------------------- LOOP --------------------
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill(BLACK)

    for s in stimuli:
        s.draw()

    for v in vehicles:
        v.move(stimuli)
        v.draw()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
