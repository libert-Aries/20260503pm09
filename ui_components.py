import pygame
import config

class Button:
    def __init__(self, x, y, width, height, text, font_size=36):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = config.create_font(font_size)
        self.hovered = False
    
    def draw(self, screen):
        color = config.BUTTON_HOVER if self.hovered else config.BUTTON_COLOR
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, config.TEXT_COLOR, self.rect, 2, border_radius=8)
        
        text_surface = self.font.render(self.text, True, config.TEXT_COLOR)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class TextInput:
    def __init__(self, x, y, width, height, font_size=36):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = ""
        self.font = config.create_font(font_size)
        self.active = False
    
    def draw(self, screen):
        color = config.TEXT_COLOR if self.active else config.BUTTON_COLOR
        pygame.draw.rect(screen, config.BUTTON_COLOR, self.rect)
        pygame.draw.rect(screen, color, self.rect, 2)
        
        display_text = self.text + "|" if self.active else self.text
        text_surface = self.font.render(display_text, True, config.TEXT_COLOR)
        screen.blit(text_surface, (self.rect.x + 10, self.rect.y + 10))
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                return self.text
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif len(self.text) < 10:
                self.text += event.unicode
        return None

class PowerBar:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.power = 0
    
    def draw(self, screen):
        pygame.draw.rect(screen, config.BUTTON_COLOR, (self.x, self.y, self.width, self.height))
        
        fill_width = int((self.power / config.MAX_POWER) * self.width)
        if self.power < 10:
            fill_color = (0, 255, 0)
        elif self.power < 18:
            fill_color = (255, 255, 0)
        else:
            fill_color = (255, 0, 0)
        
        pygame.draw.rect(screen, fill_color, (self.x, self.y, fill_width, self.height))
        pygame.draw.rect(screen, config.TEXT_COLOR, (self.x, self.y, self.width, self.height), 2)
        
        font = config.create_font(28)
        text = font.render(f"力度: {int(self.power)}", True, config.TEXT_COLOR)
        screen.blit(text, (self.x, self.y - 25))

class AngleIndicator:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = 45
    
    def draw(self, screen, start_pos, end_pos):
        if start_pos and end_pos:
            pygame.draw.line(screen, (255, 255, 0), start_pos, end_pos, 3)
            
            dx = start_pos[0] - end_pos[0]
            dy = start_pos[1] - end_pos[1]
            import math
            if dx != 0:
                angle = math.degrees(math.atan2(dy, dx))
            else:
                angle = 90
            
            font = config.create_font(28)
            text = font.render(f"角度: {int(angle)}°", True, config.TEXT_COLOR)
            screen.blit(text, (start_pos[0] - 50, start_pos[1] - 50))
