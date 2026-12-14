import math
import pygame

class Particle:
    def __init__(self, pos: pygame.Vector2, radius: float):
        self.pos = pos
        self.vel = pygame.Vector2(0, 0)
        self.force = pygame.Vector2(0, 0)
        self.radius = radius

    pos: pygame.Vector2
    vel: pygame.Vector2
    force: pygame.Vector2
    radius: float

pygame.init()

WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Test")
clock = pygame.time.Clock()

dt: float = 1/60

radius: float = 10
particles: list[Particle] = []
for x in range(0, 5):
    for y in range(0, 5):
        particles.append(Particle(pygame.Vector2(radius*2 + radius*10*x, radius*2 + radius*4*y), radius))

particles[0].force += pygame.Vector2(1, 0)

def draw():
    for p in particles:
        pygame.draw.circle(screen, (255, 0, 0), p.pos, radius)

def do_physics():
    for p in particles:
        p.vel += p.force
        p.pos += p.vel
        p.force = pygame.Vector2(0, 0)

def process_walls():
    for p in particles:
        # check y
        if (p.pos.y + p.radius) > HEIGHT:
            p.pos.y = HEIGHT - p.radius
            p.vel.y *= -1

        if (p.pos.y - p.radius) < 0:
            p.pos.y = p.radius
            p.vel.y *= -1

        # check x
        if (p.pos.x + p.radius) > WIDTH:
            p.pos.x = WIDTH - p.radius
            p.vel.x *= -1

        if (p.pos.x - p.radius) < 0:
            p.pos.x = p.radius
            p.vel.x *= -1

def collided_at(ab: pygame.Vector2, d_vel: pygame.Vector2, r: float) -> float:
    a = d_vel.x*d_vel.x + d_vel.y*d_vel.y
    b = 2*(ab.x*d_vel.x + ab.y*d_vel.y)
    c = ab.x*ab.x + ab.y*ab.y - r*r

    if a == 0:
        return math.nan

    d = b*b - 4*a*c

    if d < 0:
        return math.nan

    d_sqrt = math.sqrt(d)

    t: float = (-b - d_sqrt) / (2*a)
    if t >= 0 and t <= 1:
        return t
    
    t = (-b + d_sqrt) / (2*a); 
    if t >= 0 and t <= 1:
        return t

    return math.nan

def collide():
    for a in range(len(particles)):
        for b in range(a + 1, len(particles)):
            particles[a].pos -= particles[a].vel
            particles[b].pos -= particles[b].vel

            ab = particles[b].pos - particles[a].pos
            if ab.magnitude() == 0: continue
            ab_norm = ab.normalize()
            d_vel = particles[b].vel - particles[a].vel

            v_rel = ab_norm.dot(d_vel)
            if v_rel >= 0:
                particles[a].pos += particles[a].vel
                particles[b].pos += particles[b].vel
                continue

            r: float = particles[a].radius + particles[b].radius
            t: float = collided_at(ab, d_vel, r)
            if (math.isnan(t)):
                particles[a].pos += particles[a].vel
                particles[b].pos += particles[b].vel
                continue

            particles[a].pos += particles[a].vel * t
            particles[b].pos += particles[b].vel * t

            momentum: float = (-(2)*v_rel)/(2)

            particles[a].vel -= ab_norm * (momentum / 1)
            particles[b].vel += ab_norm * (momentum / 1)

            particles[a].pos += particles[a].vel * (1 - t)
            particles[b].pos += particles[b].vel * (1 - t)

font = pygame.font.SysFont("Arial", 20)
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((30, 30, 30))

    # drawing particles
    draw()
    
    # applying gravity
    for p in particles: p.force += (0, 9.81*dt)

    # doing physics
    do_physics()

    # wall collisions
    process_walls()

    # particles collision
    collide()

    fps = clock.get_fps()
    fps = font.render(f"FPS: {clock.get_fps():.1f}", True, (255, 255, 255))
    screen.blit(fps, (10, 10))

    pygame.display.flip()

    clock.tick(60)


pygame.quit()