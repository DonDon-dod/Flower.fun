import pygame
import sys

pygame.init()

# ----- Setup -----
WIDTH, HEIGHT = 960, 540
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sprite Fighting Game")

FPS = 60
GROUND_Y = HEIGHT - 80
GRAVITY = 0.6
MOVE_SPEED = 5
JUMP_SPEED = 13
ATTACK_COOLDOWN = 500
HIT_STUN = 400
MAX_HEALTH = 100

WHITE = (255, 255, 255)
GREY = (180, 180, 180)
BLUE = (65, 105, 225)
RED = (220, 20, 60)

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 26)

# ----- Load Images -----
background = pygame.image.load("background.png")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

fighter1_img = pygame.image.load("fighter1.png")
fighter2_img = pygame.image.load("fighter2.png")

FIGHTER_WIDTH, FIGHTER_HEIGHT = 60, 120
fighter1_img = pygame.transform.scale(fighter1_img, (FIGHTER_WIDTH, FIGHTER_HEIGHT))
fighter2_img = pygame.transform.scale(fighter2_img, (FIGHTER_WIDTH, FIGHTER_HEIGHT))

# ----- Fighter Class -----
class Fighter:
    def __init__(self, x, image, facing_left=False, controls=None):
        self.rect = pygame.Rect(x, GROUND_Y - FIGHTER_HEIGHT, FIGHTER_WIDTH, FIGHTER_HEIGHT)
        self.image = image
        self.facing_left = facing_left
        self.vel_y = 0
        self.on_ground = True
        self.health = MAX_HEALTH
        self.last_attack = 0
        self.hit_stun_until = 0
        self.controls = controls

    def input(self, keys, now):
        if now < self.hit_stun_until:
            return

        if self.controls:
            if keys[self.controls['left']]:
                self.rect.x -= MOVE_SPEED
                self.facing_left = True
            if keys[self.controls['right']]:
                self.rect.x += MOVE_SPEED
                self.facing_left = False
            if keys[self.controls['jump']] and self.on_ground:
                self.vel_y = -JUMP_SPEED
                self.on_ground = False
            if keys[self.controls['attack']] and now - self.last_attack > ATTACK_COOLDOWN:
                self.last_attack = now
                return self.attack_hitbox()

    def physics(self):
        self.vel_y += GRAVITY
        self.rect.y += self.vel_y

        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.vel_y = 0
            self.on_ground = True

        self.rect.x = max(0, min(self.rect.x, WIDTH - self.rect.width))

    def attack_hitbox(self):
        offset = -10 if self.facing_left else self.rect.width + 10
        return pygame.Rect(self.rect.x + offset, self.rect.y + 20, 20, 40)

    def draw(self, surface):
        flipped = pygame.transform.flip(self.image, self.facing_left, False)
        surface.blit(flipped, self.rect.topleft)

def draw_health_bar(x, y, percent, color):
    pygame.draw.rect(WIN, GREY, (x, y, 200, 20))
    pygame.draw.rect(WIN, color, (x, y, max(0, percent * 2), 20))

def reset_round(p1, p2):
    p1.rect.topleft = (150, GROUND_Y - FIGHTER_HEIGHT)
    p2.rect.topright = (WIDTH - 150, GROUND_Y - FIGHTER_HEIGHT)
    p1.health = p2.health = MAX_HEALTH
    p1.facing_left, p2.facing_left = False, True

# ----- Controls -----
controls_p1 = {'left': pygame.K_a, 'right': pygame.K_d, 'jump': pygame.K_w, 'attack': pygame.K_s}
controls_p2 = {'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'jump': pygame.K_UP, 'attack': pygame.K_DOWN}

# ----- Fighters -----
p1 = Fighter(150, fighter1_img, False, controls_p1)
p2 = Fighter(WIDTH - 150 - FIGHTER_WIDTH, fighter2_img, True, controls_p2)

round_over = False
round_over_time = 0

# ----- Main Loop -----
while True:
    dt = clock.tick(FPS)
    now = pygame.time.get_ticks()
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    if round_over and now - round_over_time > 2000:
        reset_round(p1, p2)
        round_over = False

    if not round_over:
        hitbox1 = p1.input(keys, now)
        hitbox2 = p2.input(keys, now)
        p1.physics()
        p2.physics()

        if hitbox1 and hitbox1.colliderect(p2.rect):
            p2.health -= 10
            p2.hit_stun_until = now + HIT_STUN
        if hitbox2 and hitbox2.colliderect(p1.rect):
            p1.health -= 10
            p1.hit_stun_until = now + HIT_STUN

        if p1.health <= 0 or p2.health <= 0:
            round_over = True
            round_over_time = now

    # ----- Draw -----
    WIN.blit(background, (0, 0))
    p1.draw(WIN)
    p2.draw(WIN)
    draw_health_bar(40, 20, p1.health, BLUE)
    draw_health_bar(WIDTH - 240, 20, p2.health, RED)

    if round_over:
        text = font.render("KO!", True, WHITE)
        WIN.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 40))

    pygame.display.update()
