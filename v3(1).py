import pygame
import math
import random

pygame.init()

WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Braitenberg Vehicles - Type 3")

font = pygame.font.SysFont("Arial", 16)
small_font = pygame.font.SysFont("Arial", 14)
clock = pygame.time.Clock()
fps = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
RED = (255, 50, 50)
BLUE = (50, 50, 255)
GREEN = (0, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
ORANGE = (255, 165, 0)


class Stimulus:
    def __init__(self, position, color, label):
        self.position = pygame.math.Vector2(position)
        self.color = color
        self.radius = 60
        self.label = label

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, self.position, self.radius)
        label_surf = font.render(self.label, True, BLACK)
        surface.blit(label_surf, self.position - pygame.math.Vector2(20, -self.radius - 10))


class Vehicle:
    def __init__(self, position, direction, behavior_type, color, label):
        self.position = pygame.math.Vector2(position)
        self.direction = direction  # In degrees
        self.radius = 20  # Increased size
        self.sensor_offset = 30
        self.behavior_type = behavior_type  # "3a", "3b", or "3c"
        self.color = color
        self.label = label

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, self.position, self.radius)
        pygame.draw.circle(surface, GREEN, self.get_sensor_position(), 6)
        # Draw label near the vehicle
        label_surface = small_font.render(self.label, True, WHITE)
        label_pos = self.position + pygame.math.Vector2(-self.radius, -self.radius - 20)
        surface.blit(label_surface, label_pos)

    def get_sensor_position(self):
        return self.position + pygame.math.Vector2(0, -self.sensor_offset).rotate(self.direction)

    def move(self, stimuli):
        if self.behavior_type == "3a":
            self.inhibitory_move(stimuli[0], crossed=False)
        elif self.behavior_type == "3b":
            self.inhibitory_move(stimuli[0], crossed=True)
        elif self.behavior_type == "3c":
            self.complex_move(stimuli)

    def inhibitory_move(self, stimulus, crossed=False):
        sensor = self.get_sensor_position()
        distance = sensor.distance_to(stimulus.position)
        speed = max(0, min(5, 5000 / (distance**2 + 1)))
        angle_to_stimulus = math.degrees(math.atan2(
            stimulus.position.y - self.position.y,
            stimulus.position.x - self.position.x
        ))

        if crossed:
            self.direction = (angle_to_stimulus + 180) % 360
        else:
            self.direction = angle_to_stimulus

        direction_vector = pygame.math.Vector2(0, -1).rotate(self.direction)
        self.position += direction_vector * speed

    def complex_move(self, stimuli):
        total_force = pygame.math.Vector2(0, 0)

        for stimulus, wiring in zip(stimuli, ["exc_uncrossed", "exc_crossed", "inh_uncrossed", "inh_crossed"]):
            to_stimulus = stimulus.position - self.position
            distance = max(to_stimulus.length(), 1)
            direction = to_stimulus.normalize()
            influence = 1000 / (distance**2 + 1)

            if wiring == "exc_uncrossed":
                total_force += direction * influence
            elif wiring == "exc_crossed":
                total_force -= direction * influence
            elif wiring == "inh_uncrossed":
                total_force -= direction * (influence * 0.5)
            elif wiring == "inh_crossed":
                total_force += direction * (influence * 0.5)

        if total_force.length() > 0:
            self.direction = math.degrees(math.atan2(-total_force.y, -total_force.x)) + 180
            self.position += total_force.normalize() * min(total_force.length() * 0.05, 3)


# Stimuli for each environmental quality
stimuli = [
    Stimulus((200, 200), YELLOW, "Light"),     # for 3a/3b
    Stimulus((600, 200), RED, "Heat"),         # for 3c
    Stimulus((200, 600), BLUE, "Oxygen"),      # for 3c
    Stimulus((600, 600), ORANGE, "Organic")    # for 3c
]

# Vehicles
vehicles = [
    Vehicle((100, 400), 0, "3a", CYAN, "3a: Faces stimulus (slows down)"),
    Vehicle((400, 700), 0, "3b", MAGENTA, "3b: Turns away (slows down)"),
    Vehicle((700, 400), 0, "3c", WHITE, "3c: Seeks O2/organic, avoids heat/light")
]

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill(BLACK)

    # Draw stimuli
    for stim in stimuli:
        stim.draw(screen)

    # Move and draw vehicles
    for vehicle in vehicles:
        vehicle.move(stimuli)
        vehicle.draw(screen)

    pygame.display.flip()
    clock.tick(fps)

pygame.quit()
