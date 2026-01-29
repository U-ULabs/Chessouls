import pygame
from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        # Load sprite sheet
        try:
            self.sprite_sheet = pygame.image.load(PLAYER_SPRITE_PATH).convert()
            # self.sprite_sheet.set_colorkey((128, 128, 128)) # Try grey removal if needed
            self.image = self.sprite_sheet.subsurface((10, 10, 50, 60)) # Adjust cut to see if it grabs something better
            print("Player sprite loaded")
        except Exception as e:
            print(f"Could not load sprite: {e}")
            self.image = pygame.Surface((32, 64))
            self.image.fill(RED)
            
        self.rect = self.image.get_rect(topleft = pos)
        
        # Movement
        self.direction = pygame.math.Vector2(0,0)
        self.speed = PLAYER_SPEED
        self.gravity = GRAVITY
        self.jump_speed = JUMP_FORCE
        
        # Status
        self.on_ground = False

    def get_input(self):
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_RIGHT]:
            self.direction.x = 1
        elif keys[pygame.K_LEFT]:
            self.direction.x = -1
        else:
            self.direction.x = 0
            
        if keys[pygame.K_SPACE] and self.on_ground:
            self.jump()

    def apply_gravity(self):
        self.direction.y += self.gravity
        self.rect.y += self.direction.y

    def jump(self):
        self.direction.y = self.jump_speed
        self.on_ground = False

    def update(self):
        self.get_input()
        self.rect.x += self.direction.x * self.speed
        self.apply_gravity()
        
        # Temporary floor collision for testing
        if self.rect.bottom >= SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.direction.y = 0
            self.on_ground = True
