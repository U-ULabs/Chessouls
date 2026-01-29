import pygame
from settings import *

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, distance=100):
        super().__init__()
        self.image = pygame.Surface((32, 32))
        self.image.fill((0, 255, 0)) # Green for enemies for now
        self.rect = self.image.get_rect(topleft = pos)
        
        # Movement
        self.speed = 2
        self.start_pos = pos[0]
        self.end_pos = pos[0] + distance
        self.direction = 1
        
    def update(self):
        self.rect.x += self.speed * self.direction
        
        if self.rect.x >= self.end_pos:
            self.direction = -1
        elif self.rect.x <= self.start_pos:
            self.direction = 1
