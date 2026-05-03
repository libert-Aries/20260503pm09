import pygame
import config
import math
import random

class Particle:
    def __init__(self, x, y, color, velocity, life=30):
        self.x = x
        self.y = y
        self.color = color
        self.vx = velocity[0]
        self.vy = velocity[1]
        self.life = life
        self.max_life = life
        self.size = random.randint(2, 6)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1
        return self.life > 0
    
    def draw(self, screen):
        alpha = int((self.life / self.max_life) * 255)
        surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(surface, (*self.color, alpha), (self.size, self.size), self.size)
        screen.blit(surface, (int(self.x - self.size), int(self.y - self.size)))

class ParticleSystem:
    def __init__(self):
        self.particles = []
    
    def spawn_score_particles(self, x, y, points):
        colors = {
            10: (0, 255, 0),
            20: (255, 255, 0),
            30: (255, 215, 0)
        }
        color = colors.get(points, (255, 255, 255))
        
        for _ in range(15):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 6)
            velocity = (math.cos(angle) * speed, math.sin(angle) * speed)
            self.particles.append(Particle(x, y, color, velocity, life=40))
    
    def spawn_miss_particles(self, x, y):
        for _ in range(8):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, 3)
            velocity = (math.cos(angle) * speed, math.sin(angle) * speed)
            self.particles.append(Particle(x, y, (150, 150, 150), velocity, life=20))
    
    def spawn_collision_particles(self, x, y):
        for _ in range(5):
            angle = random.uniform(0, math.pi)
            speed = random.uniform(1, 4)
            velocity = (math.cos(angle) * speed, -abs(math.sin(angle) * speed))
            self.particles.append(Particle(x, y, (200, 200, 200), velocity, life=25))
    
    def update(self):
        self.particles = [p for p in self.particles if p.update()]
    
    def draw(self, screen):
        for p in self.particles:
            p.draw(screen)

class ScorePopup:
    def __init__(self, x, y, text, color=(255, 255, 0)):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 60
        self.max_life = 60
        self.font = pygame.font.Font(None, 48)
    
    def update(self):
        self.y -= 1
        self.life -= 1
        return self.life > 0
    
    def draw(self, screen):
        alpha = int((self.life / self.max_life) * 255)
        text_surface = self.font.render(self.text, True, self.color)
        
        temp_surface = pygame.Surface((text_surface.get_width(), text_surface.get_height()), pygame.SRCALPHA)
        temp_surface.blit(text_surface, (0, 0))
        temp_surface.set_alpha(alpha)
        
        screen.blit(temp_surface, (int(self.x - text_surface.get_width() // 2), int(self.y)))

class HintMessage:
    def __init__(self, text, color=(255, 200, 100)):
        self.text = text
        self.color = color
        self.life = 90
        self.font = pygame.font.Font(None, 32)
    
    def update(self):
        self.life -= 1
        return self.life > 0
    
    def draw(self, screen, x, y):
        alpha = min(255, self.life * 3)
        text_surface = self.font.render(self.text, True, self.color)
        
        bg_rect = pygame.Rect(x - text_surface.get_width() // 2 - 10, y - 5, 
                              text_surface.get_width() + 20, text_surface.get_height() + 10)
        pygame.draw.rect(screen, (30, 30, 30), bg_rect, border_radius=5)
        pygame.draw.rect(screen, self.color, bg_rect, 2, border_radius=5)
        
        temp_surface = pygame.Surface((text_surface.get_width(), text_surface.get_height()), pygame.SRCALPHA)
        temp_surface.blit(text_surface, (0, 0))
        temp_surface.set_alpha(alpha)
        
        screen.blit(temp_surface, (x - text_surface.get_width() // 2, y))
