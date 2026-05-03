import math
import config

class Ball:
    def __init__(self, x, y, skin_index=0):
        self.x = x
        self.y = y
        self.radius = config.BALL_RADIUS
        self.vx = 0
        self.vy = 0
        self.is_flying = False
        self.skin_index = skin_index
        self.rotation = 0
    
    def set_velocity(self, angle, power):
        radians = math.radians(angle)
        self.vx = power * math.cos(radians)
        self.vy = -power * math.sin(radians)
        self.is_flying = True
    
    def update(self):
        if not self.is_flying:
            return
        
        self.vy += config.GRAVITY
        self.x += self.vx
        self.y += self.vy
        self.rotation += self.vx * 2
        
        if self.y > config.SCREEN_HEIGHT + 100:
            self.is_flying = False
            return 'missed'
        
        return None
    
    def draw(self, screen, skin_index=None):
        skin = config.BALL_SKINS[skin_index if skin_index is not None else self.skin_index]
        
        pygame.draw.circle(screen, skin['color'], (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, skin['outline'], (int(self.x), int(self.y)), self.radius, 3)
        
        import pygame
        surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.line(surface, skin['outline'], (self.radius, 0), (self.radius, self.radius * 2), 2)
        pygame.draw.line(surface, skin['outline'], (0, self.radius), (self.radius * 2, self.radius), 2)
        
        rotated = pygame.transform.rotate(surface, self.rotation)
        rotated_rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(rotated, rotated_rect)
    
    def get_rect(self):
        import pygame
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

class Hoop:
    def __init__(self, x, y, distance_type='short'):
        self.x = x
        self.y = y
        self.width = config.HOOP_WIDTH
        self.height = config.HOOP_HEIGHT
        self.distance_type = distance_type
        self.set_points()
    
    def set_points(self):
        if self.distance_type == 'short':
            self.points = config.POINTS_SHORT
        elif self.distance_type == 'mid':
            self.points = config.POINTS_MID
        else:
            self.points = config.POINTS_LONG
    
    def get_hoop_rect(self):
        import pygame
        return pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)
    
    def get_backboard_rect(self):
        import pygame
        return pygame.Rect(self.x + self.width // 2, self.y - 40, config.BACKBOARD_WIDTH - self.width // 2, config.BACKBOARD_HEIGHT)
    
    def check_score(self, ball):
        hoop_rect = self.get_hoop_rect()
        
        if (ball.vy > 0 and 
            ball.x > hoop_rect.left + 5 and 
            ball.x < hoop_rect.right - 5 and
            ball.y + ball.radius > hoop_rect.top - 5 and
            ball.y + ball.radius < hoop_rect.bottom + 10):
            return True
        return False
    
    def check_backboard_collision(self, ball):
        backboard_rect = self.get_backboard_rect()
        ball_rect = ball.get_rect()
        
        if ball_rect.colliderect(backboard_rect):
            if abs(ball.vx) > 0.5:
                ball.vx = -ball.vx * 0.6
            return True
        return False
    
    def check_rim_collision(self, ball):
        left_rim_x = self.x - self.width // 2
        right_rim_x = self.x + self.width // 2
        rim_y = self.y
        
        dist_left = math.hypot(ball.x - left_rim_x, ball.y - rim_y)
        dist_right = math.hypot(ball.x - right_rim_x, ball.y - rim_y)
        
        collided = False
        
        if dist_left < ball.radius + 5:
            angle = math.atan2(ball.y - rim_y, ball.x - left_rim_x)
            speed = math.hypot(ball.vx, ball.vy) * 0.7
            ball.vx = speed * math.cos(angle)
            ball.vy = speed * math.sin(angle)
            collided = True
        
        if dist_right < ball.radius + 5:
            angle = math.atan2(ball.y - rim_y, ball.x - right_rim_x)
            speed = math.hypot(ball.vx, ball.vy) * 0.7
            ball.vx = speed * math.cos(angle)
            ball.vy = speed * math.sin(angle)
            collided = True
        
        return collided
    
    def draw(self, screen):
        import pygame
        
        backboard_x = self.x + self.width // 2
        backboard_y = self.y - 40
        pygame.draw.rect(screen, config.BACKBOARD_COLOR, 
                        (backboard_x, backboard_y, config.BACKBOARD_WIDTH - self.width // 2, config.BACKBOARD_HEIGHT))
        pygame.draw.rect(screen, (100, 100, 100), 
                        (backboard_x, backboard_y, config.BACKBOARD_WIDTH - self.width // 2, config.BACKBOARD_HEIGHT), 3)
        
        target_rect = pygame.Rect(backboard_x + 20, backboard_y + 20, 50, 40)
        pygame.draw.rect(screen, (200, 50, 50), target_rect, 2)
        
        hoop_rect = self.get_hoop_rect()
        pygame.draw.rect(screen, config.HOOP_COLOR, hoop_rect)
        
        net_color = (200, 200, 200)
        for i in range(3):
            offset_y = i * 15
            pygame.draw.line(screen, net_color,
                           (hoop_rect.left + 10, hoop_rect.bottom),
                           (hoop_rect.left + 20 + i * 5, hoop_rect.bottom + offset_y + 15), 2)
            pygame.draw.line(screen, net_color,
                           (hoop_rect.right - 10, hoop_rect.bottom),
                           (hoop_rect.right - 20 - i * 5, hoop_rect.bottom + offset_y + 15), 2)
        
        pygame.draw.circle(screen, (200, 100, 50), (hoop_rect.left, hoop_rect.centery), 6)
        pygame.draw.circle(screen, (200, 100, 50), (hoop_rect.right, hoop_rect.centery), 6)
