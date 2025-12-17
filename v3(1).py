import pygame
import math

pygame.init()

# ---------------- WINDOW SETUP ----------------
WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Braitenberg Vehicles – Type 3 (Correct Logic)")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 14)

# ---------------- COLORS ----------------
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 80, 80)
BLUE = (80, 80, 255)
GREEN = (0, 255, 0)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)

# ---------------- STIMULUS ----------------
class Stimulus:
    def __init__(self, pos, color, label):
        self.pos = pygame.math.Vector2(pos)
        self.color = color
        self.label = label
        self.radius = 50

    def draw(self):
        pygame.draw.circle(screen, self.color, self.pos, self.radius)
        text = font.render(self.label, True, BLACK)
        screen.blit(text, self.pos + pygame.math.Vector2(-25, -70))

# ---------------- VEHICLE ----------------
class Vehicle:
    def __init__(self, pos, behavior, color, label):
        self.pos = pygame.math.Vector2(pos)
        self.angle = 0
        self.behavior = behavior
        self.color = color
        self.label = label

        self.radius = 15
        self.sensor_offset = 25
        self.speed = 2

    # ---------- SENSOR POSITIONS ----------
    def sensor(self, offset_angle):
        return self.pos + pygame.math.Vector2(
            0, -self.sensor_offset
        ).rotate(self.angle + offset_angle)

    # ---------- DRAW ----------
    def draw(self):
        pygame.draw.circle(screen, self.color, self.pos, self.radius)

        left = self.sensor(-30)
        right = self.sensor(30)

        pygame.draw.circle(screen, GREEN, left, 4)
        pygame.draw.circle(screen, GREEN, right, 4)

        text = font.render(self.label, True, WHITE)
        screen.blit(text, self.pos + pygame.math.Vector2(-30, -35))

    # ---------- MOVE ----------
    def move(self, stimuli):
        if self.behavior == "3a":
            self.type3(stimuli[0], crossed=False)
        elif self.behavior == "3b":
            self.type3(stimuli[0], crossed=True)
        elif self.behavior == "3c":
            self.type3c(stimuli)

    # ---------- TYPE 3a & 3b ----------
    def type3(self, stimulus, crossed):
        L = self.sensor(-30)
        R = self.sensor(30)

        dL = L.distance_to(stimulus.pos)
        dR = R.distance_to(stimulus.pos)

        sL = 3000 / (dL**2 + 1)
        sR = 3000 / (dR**2 + 1)

        if crossed:
            turn = sL - sR
        else:
            turn = sR - sL

        self.angle += turn * 0.05
        self.pos += pygame.math.Vector2(0, -1).rotate(self.angle) * self.speed

    # ---------- TYPE 3c ----------
    def type3c(self, stimuli):
        force = pygame.math.Vector2(0, 0)

        for stim in stimuli:
            vec = stim.pos - self.pos
            dist = max(vec.length(), 1)
            vec.normalize_ip()

            strength = 800 / (dist**2 + 1)

            if stim.label in ["Oxygen", "Organic"]:
                force += vec * strength
            else:
                force -= vec * strength

        if force.length() > 0:
            self.angle = force.angle_to(pygame.math.Vector2(0, -1))
            self.pos += force.normalize() * 2

# ---------------- STIMULI ----------------
stimuli = [
    Stimulus((200, 200), YELLOW, "Light"),
    Stimulus((600, 200), RED, "Heat"),
    Stimulus((200, 600), BLUE, "Oxygen"),
    Stimulus((600, 600), ORANGE, "Organic"),
]

# ---------------- VEHICLES ----------------
vehicles = [
    Vehicle((100, 400), "3a", CYAN, "3a: approaches"),
    Vehicle((400, 700), "3b", MAGENTA, "3b: avoids"),
    Vehicle((700, 400), "3c", WHITE, "3c: survival"),
]

# ---------------- MAIN LOOP ----------------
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
