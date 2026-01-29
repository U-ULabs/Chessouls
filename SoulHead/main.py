import pygame
import sys
from settings import *
from player import Player
from enemy import Enemy

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('SoulHead')
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Background
        try:
            self.background = pygame.image.load('map_reference.jpg').convert()
            self.background = pygame.transform.scale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except Exception as e:
            print(f"Could not load background: {e}")
            self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.background.fill((50, 50, 50))
        
        # Sprites
        self.player_group = pygame.sprite.GroupSingle()
        self.player = Player((100, SCREEN_HEIGHT - 200)) # Start higher
        self.player_group.add(self.player)
        
        self.enemy_group = pygame.sprite.Group()
        # Placing enemies roughly where they are in the map image
        # Middle platform skeleton
        self.enemy_group.add(Enemy((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2), 100))
        # Top right platform
        self.enemy_group.add(Enemy((SCREEN_WIDTH - 200, 200), 100))
        # Bottom right plant/enemy
        self.enemy_group.add(Enemy((SCREEN_WIDTH - 300, SCREEN_HEIGHT - 100), 50))

    def run(self):
        while self.running:
            self.events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

    def update(self):
        self.player_group.update()
        self.enemy_group.update()

    def draw(self):
        self.screen.blit(self.background, (0, 0))
        self.player_group.draw(self.screen)
        self.enemy_group.draw(self.screen)
        pygame.display.update()

if __name__ == '__main__':
    game = Game()
    game.run()
