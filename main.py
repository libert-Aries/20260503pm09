import pygame
import sys
import math
import random

import config
from game_states import GameState
from ui_components import Button, PowerBar, AngleIndicator, TextInput
from physics import Ball, Hoop
from data_manager import DataManager
from effects import ParticleSystem, ScorePopup, HintMessage, SoundManager

config.ensure_dirs()

class GameMode:
    CAMPAIGN = 'campaign'
    TIME = 'time'

class BasketballGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption("物理投篮小游戏")
        self.clock = pygame.time.Clock()
        self.font_large = config.create_font(64)
        self.font_medium = config.create_font(48)
        self.font_small = config.create_font(32)
        
        self.data_manager = DataManager()
        self.particle_system = ParticleSystem()
        self.sound_manager = SoundManager(self.data_manager.settings['sound_enabled'])
        self.score_popups = []
        self.hint_messages = []
        
        self.state = GameState.MAIN_MENU
        self.running = True
        
        self.game_mode = GameMode.CAMPAIGN
        self.current_level = 1
        self.score = 0
        self.balls_made = 0
        self.misses = 0
        self.time_left = config.TIME_LIMIT
        
        self.ball_start_x = 100
        self.ball_start_y = config.SCREEN_HEIGHT - 150
        self.ball = Ball(self.ball_start_x, self.ball_start_y, self.data_manager.settings['current_skin'])
        
        self.dragging = False
        self.drag_start = None
        self.drag_end = None
        self.power_bar = PowerBar(50, 50, 200, 25)
        self.angle_indicator = AngleIndicator(0, 0)
        
        self.hoop = None
        self.set_hoop_for_level(1)
        
        self.waiting_for_ball = False
        self.need_new_ball = False
        self.last_result = None
        
        self.music_enabled = self.data_manager.settings['music_enabled']
        self.sound_enabled = self.data_manager.settings['sound_enabled']
        
        self.create_buttons()
        
        try:
            pygame.mixer.init()
        except:
            pass
    
    def create_buttons(self):
        btn_width = 250
        btn_height = 50
        center_x = config.SCREEN_WIDTH // 2 - btn_width // 2
        
        self.menu_buttons = {
            'campaign': Button(center_x, 200, btn_width, btn_height, "闯关模式"),
            'time': Button(center_x, 270, btn_width, btn_height, "限时模式"),
            'leaderboard': Button(center_x, 340, btn_width, btn_height, "排行榜"),
            'skin': Button(center_x, 410, btn_width, btn_height, "皮肤选择"),
            'settings': Button(center_x, 480, btn_width, btn_height, "设置"),
            'quit': Button(center_x, 550, btn_width, btn_height, "退出游戏")
        }
        
        self.pause_buttons = {
            'resume': Button(center_x, 250, btn_width, btn_height, "继续游戏"),
            'restart': Button(center_x, 320, btn_width, btn_height, "重新开始"),
            'menu': Button(center_x, 390, btn_width, btn_height, "返回菜单")
        }
        
        self.gameover_buttons = {
            'restart': Button(center_x, 500, btn_width, btn_height, "重新开始"),
            'menu': Button(center_x, 570, btn_width, btn_height, "返回菜单")
        }
        
        self.leaderboard_buttons = {
            'back': Button(center_x, 550, btn_width, btn_height, "返回")
        }
        
        self.skin_buttons = {}
        for i, skin in enumerate(config.BALL_SKINS):
            btn_x = 200 + i * 200
            self.skin_buttons[f'skin_{i}'] = Button(btn_x, 350, 180, 50, skin['name'])
        self.skin_buttons['back'] = Button(center_x, 450, btn_width, btn_height, "返回")
        
        self.settings_buttons = {
            'music': Button(center_x, 250, btn_width, btn_height, "背景音乐: 开" if self.music_enabled else "背景音乐: 关"),
            'sound': Button(center_x, 320, btn_width, btn_height, "音效: 开" if self.sound_enabled else "音效: 关"),
            'back': Button(center_x, 450, btn_width, btn_height, "返回")
        }
        
        self.level_buttons = {}
        for i in range(1, config.MAX_LEVELS + 1):
            row = (i - 1) // 5
            col = (i - 1) % 5
            btn_x = 150 + col * 140
            btn_y = 200 + row * 100
            self.level_buttons[f'level_{i}'] = Button(btn_x, btn_y, 120, 80, f"第{i}关", font_size=28)
        self.level_buttons['back'] = Button(center_x, 500, btn_width, btn_height, "返回")
        
        self.game_buttons = {
            'pause': Button(config.SCREEN_WIDTH - 110, 10, 100, 40, "暂停", font_size=28)
        }
        
        self.name_input = TextInput(center_x, 380, 250, 50)
    
    def set_hoop_for_level(self, level):
        base_x = 400 + (level - 1) * 40
        base_y = 250 + random.randint(-30, 30)
        
        if level <= 3:
            distance_type = 'short'
        elif level <= 6:
            distance_type = 'mid'
        else:
            distance_type = 'long'
        
        self.hoop = Hoop(base_x, base_y, distance_type)
    
    def set_random_hoop(self):
        distance_choices = ['short', 'mid', 'long']
        distance_type = random.choice(distance_choices)
        
        if distance_type == 'short':
            x = random.randint(350, 450)
        elif distance_type == 'mid':
            x = random.randint(500, 650)
        else:
            x = random.randint(700, 850)
        
        y = random.randint(200, 320)
        self.hoop = Hoop(x, y, distance_type)
    
    def reset_game(self, mode=GameMode.CAMPAIGN, level=1):
        self.game_mode = mode
        self.score = 0
        self.balls_made = 0
        self.misses = 0
        self.time_left = config.TIME_LIMIT
        self.current_level = level
        self.waiting_for_ball = False
        self.need_new_ball = False
        self.last_result = None
        self.score_popups = []
        self.hint_messages = []
        self.particle_system = ParticleSystem()
        
        self.ball = Ball(self.ball_start_x, self.ball_start_y, self.data_manager.settings['current_skin'])
        
        if mode == GameMode.CAMPAIGN:
            self.set_hoop_for_level(level)
            self.state = GameState.PLAYING_CAMPAIGN
        else:
            self.set_random_hoop()
            self.state = GameState.PLAYING_TIME
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if self.state == GameState.MAIN_MENU:
                self.handle_menu_events(event)
            elif self.state == GameState.LEVEL_SELECT:
                self.handle_level_select_events(event)
            elif self.state in [GameState.PLAYING_CAMPAIGN, GameState.PLAYING_TIME]:
                self.handle_game_events(event)
            elif self.state == GameState.PAUSED:
                self.handle_pause_events(event)
            elif self.state == GameState.GAME_OVER:
                self.handle_gameover_events(event)
            elif self.state == GameState.LEADERBOARD:
                self.handle_leaderboard_events(event)
            elif self.state == GameState.SKIN_SELECT:
                self.handle_skin_events(event)
            elif self.state == GameState.SETTINGS:
                self.handle_settings_events(event)
    
    def handle_menu_events(self, event):
        for key, btn in self.menu_buttons.items():
            if btn.handle_event(event):
                if key == 'campaign':
                    self.state = GameState.LEVEL_SELECT
                elif key == 'time':
                    self.reset_game(GameMode.TIME)
                elif key == 'leaderboard':
                    self.state = GameState.LEADERBOARD
                elif key == 'skin':
                    self.state = GameState.SKIN_SELECT
                elif key == 'settings':
                    self.state = GameState.SETTINGS
                elif key == 'quit':
                    self.running = False
    
    def handle_level_select_events(self, event):
        for key, btn in self.level_buttons.items():
            if key.startswith('level_'):
                level_num = int(key.split('_')[1])
                if level_num > self.data_manager.unlocked_levels:
                    if event.type == pygame.MOUSEBUTTONDOWN and btn.rect.collidepoint(event.pos):
                        pass
                    continue
            
            if btn.handle_event(event):
                if key == 'back':
                    self.state = GameState.MAIN_MENU
                elif key.startswith('level_'):
                    level_num = int(key.split('_')[1])
                    self.reset_game(GameMode.CAMPAIGN, level_num)
    
    def handle_game_events(self, event):
        if self.game_buttons['pause'].handle_event(event):
            self.state = GameState.PAUSED
            return
        
        if self.waiting_for_ball:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos
            dist = math.hypot(mouse_pos[0] - self.ball.x, mouse_pos[1] - self.ball.y)
            
            if dist < self.ball.radius * 3 and not self.ball.is_flying:
                self.dragging = True
                self.drag_start = mouse_pos
                self.drag_end = mouse_pos
        
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.drag_end = event.pos
        
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
            self.dragging = False
            
            if self.drag_start and self.drag_end:
                dx = self.drag_start[0] - self.drag_end[0]
                dy = self.drag_start[1] - self.drag_end[1]
                
                distance = math.hypot(dx, dy)
                power = min(config.MAX_POWER, max(config.MIN_POWER, distance / 10))
                
                if dx != 0:
                    angle = math.degrees(math.atan2(dy, dx))
                else:
                    angle = 90 if dy > 0 else -90
                
                if angle < 0:
                    self.hint_messages.append(HintMessage("角度偏左!", (255, 100, 100)))
                elif power < 8 and self.hoop.distance_type != 'short':
                    self.hint_messages.append(HintMessage("力度不足!", (255, 200, 100)))
                elif power > 22:
                    self.hint_messages.append(HintMessage("力度太大!", (255, 100, 100)))
                
                if dx > 0:
                    self.ball.set_velocity(max(0, angle), power)
                    self.waiting_for_ball = True
                    self.last_result = None
            
            self.drag_start = None
            self.drag_end = None
    
    def handle_pause_events(self, event):
        for key, btn in self.pause_buttons.items():
            if btn.handle_event(event):
                if key == 'resume':
                    if self.game_mode == GameMode.CAMPAIGN:
                        self.state = GameState.PLAYING_CAMPAIGN
                    else:
                        self.state = GameState.PLAYING_TIME
                elif key == 'restart':
                    if self.game_mode == GameMode.CAMPAIGN:
                        self.reset_game(GameMode.CAMPAIGN, self.current_level)
                    else:
                        self.reset_game(GameMode.TIME)
                elif key == 'menu':
                    self.state = GameState.MAIN_MENU
    
    def handle_gameover_events(self, event):
        if self.game_mode == GameMode.TIME and self.name_input.active:
            result = self.name_input.handle_event(event)
            if result:
                if self.score > 0:
                    self.data_manager.add_score(result, self.score, 'time')
                self.name_input.text = ""
                self.name_input.active = False
            return
        
        for key, btn in self.gameover_buttons.items():
            if btn.handle_event(event):
                if key == 'restart':
                    if self.game_mode == GameMode.CAMPAIGN:
                        self.reset_game(GameMode.CAMPAIGN, self.current_level)
                    else:
                        self.reset_game(GameMode.TIME)
                elif key == 'menu':
                    self.state = GameState.MAIN_MENU
    
    def handle_leaderboard_events(self, event):
        for key, btn in self.leaderboard_buttons.items():
            if btn.handle_event(event):
                self.state = GameState.MAIN_MENU
    
    def handle_skin_events(self, event):
        for key, btn in self.skin_buttons.items():
            if btn.handle_event(event):
                if key == 'back':
                    self.state = GameState.MAIN_MENU
                elif key.startswith('skin_'):
                    skin_idx = int(key.split('_')[1])
                    self.data_manager.settings['current_skin'] = skin_idx
                    self.data_manager.save_settings()
                    self.ball.skin_index = skin_idx
    
    def handle_settings_events(self, event):
        for key, btn in self.settings_buttons.items():
            if btn.handle_event(event):
                if key == 'back':
                    self.state = GameState.MAIN_MENU
                elif key == 'music':
                    self.music_enabled = not self.music_enabled
                    btn.text = "背景音乐: 开" if self.music_enabled else "背景音乐: 关"
                    self.data_manager.settings['music_enabled'] = self.music_enabled
                    self.data_manager.save_settings()
                elif key == 'sound':
                    self.sound_enabled = not self.sound_enabled
                    btn.text = "音效: 开" if self.sound_enabled else "音效: 关"
                    self.data_manager.settings['sound_enabled'] = self.sound_enabled
                    self.data_manager.save_settings()
                    self.sound_manager.toggle_sound(self.sound_enabled)
    
    def update(self):
        self.particle_system.update()
        self.score_popups = [p for p in self.score_popups if p.update()]
        self.hint_messages = [h for h in self.hint_messages if h.update()]
        
        if self.state in [GameState.PLAYING_CAMPAIGN, GameState.PLAYING_TIME]:
            if self.dragging and self.drag_start and self.drag_end:
                distance = math.hypot(self.drag_start[0] - self.drag_end[0], 
                                      self.drag_start[1] - self.drag_end[1])
                self.power_bar.power = min(config.MAX_POWER, max(0, distance / 10))
            
            if self.ball.is_flying:
                result = self.ball.update()
                
                if result == 'ground_bounce':
                    self.particle_system.spawn_collision_particles(self.ball.x, self.ball.y, 'ground')
                
                hit_rim = self.hoop.check_rim_collision(self.ball)
                if hit_rim:
                    self.particle_system.spawn_collision_particles(self.ball.x, self.ball.y, 'rim')
                
                hit_backboard = self.hoop.check_backboard_collision(self.ball)
                if hit_backboard:
                    self.particle_system.spawn_collision_particles(self.ball.x, self.ball.y, 'backboard')
                
                if self.hoop.check_score(self.ball):
                    self.last_result = 'score'
                    points = self.hoop.points
                    self.score += points
                    self.balls_made += 1
                    self.particle_system.spawn_score_particles(self.hoop.x, self.hoop.y, points)
                    self.score_popups.append(ScorePopup(self.hoop.x, self.hoop.y - 50, f"+{points}!"))
                    
                    if self.game_mode == GameMode.TIME and not self.ball.bounced_on_ground:
                        pass
                
                if result == 'missed':
                    if self.last_result is None:
                        self.last_result = 'miss'
                        self.misses += 1
                        self.particle_system.spawn_miss_particles(self.ball.x, config.SCREEN_HEIGHT - 50)
                elif result == 'stopped':
                    if self.last_result is None:
                        self.last_result = 'miss'
                        self.misses += 1
                        self.particle_system.spawn_miss_particles(self.ball.x, config.SCREEN_HEIGHT - 50)
            
            if self.waiting_for_ball and not self.ball.is_flying:
                self.waiting_for_ball = False
                
                if self.game_mode == GameMode.CAMPAIGN:
                    if self.balls_made >= config.BALLS_TO_PASS:
                        if self.current_level < config.MAX_LEVELS:
                            self.data_manager.unlock_level(self.current_level + 1)
                            self.current_level += 1
                            self.balls_made = 0
                            self.misses = 0
                            self.set_hoop_for_level(self.current_level)
                        else:
                            self.state = GameState.GAME_OVER
                    
                    if self.misses >= config.MAX_MISSES:
                        self.state = GameState.GAME_OVER
                
                if self.game_mode == GameMode.TIME and self.ball.has_scored:
                    self.set_random_hoop()
                
                self.ball = Ball(self.ball_start_x, self.ball_start_y, self.data_manager.settings['current_skin'])
    
    def update_timer(self):
        if self.state == GameState.PLAYING_TIME:
            self.time_left -= 1 / config.FPS
            if self.time_left <= 0:
                self.time_left = 0
                self.state = GameState.GAME_OVER
    
    def draw(self):
        self.screen.fill(config.BG_COLOR)
        
        if self.state == GameState.MAIN_MENU:
            self.draw_menu()
        elif self.state == GameState.LEVEL_SELECT:
            self.draw_level_select()
        elif self.state in [GameState.PLAYING_CAMPAIGN, GameState.PLAYING_TIME]:
            self.draw_game()
        elif self.state == GameState.PAUSED:
            self.draw_game()
            self.draw_pause_overlay()
        elif self.state == GameState.GAME_OVER:
            self.draw_game()
            self.draw_gameover()
        elif self.state == GameState.LEADERBOARD:
            self.draw_leaderboard()
        elif self.state == GameState.SKIN_SELECT:
            self.draw_skin_select()
        elif self.state == GameState.SETTINGS:
            self.draw_settings()
        
        pygame.display.flip()
    
    def draw_menu(self):
        title = self.font_large.render("🏀 物理投篮游戏", True, (255, 140, 0))
        title_rect = title.get_rect(center=(config.SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        for btn in self.menu_buttons.values():
            btn.draw(self.screen)
    
    def draw_level_select(self):
        title = self.font_large.render("选择关卡", True, config.TEXT_COLOR)
        title_rect = title.get_rect(center=(config.SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        for key, btn in self.level_buttons.items():
            if key.startswith('level_'):
                level_num = int(key.split('_')[1])
                if level_num > self.data_manager.unlocked_levels:
                    pygame.draw.rect(self.screen, (80, 80, 80), btn.rect, border_radius=8)
                    lock_text = self.font_small.render("🔒", True, (150, 150, 150))
                    lock_rect = lock_text.get_rect(center=btn.rect.center)
                    self.screen.blit(lock_text, lock_rect)
                else:
                    btn.draw(self.screen)
            else:
                btn.draw(self.screen)
    
    def draw_game(self):
        pygame.draw.rect(self.screen, config.COURT_COLOR, 
                        (0, config.SCREEN_HEIGHT - 100, config.SCREEN_WIDTH, 100))
        
        line_color = (180, 150, 110)
        pygame.draw.line(self.screen, line_color, 
                        (0, config.SCREEN_HEIGHT - 100), 
                        (config.SCREEN_WIDTH, config.SCREEN_HEIGHT - 100), 3)
        
        for x in range(0, config.SCREEN_WIDTH, 50):
            pygame.draw.line(self.screen, line_color,
                           (x, config.SCREEN_HEIGHT - 100),
                           (x + 25, config.SCREEN_HEIGHT), 2)
        
        if self.hoop:
            self.hoop.draw(self.screen)
        
        self.ball.draw(self.screen)
        
        if self.dragging and self.drag_start and self.drag_end:
            self.angle_indicator.draw(self.screen, (int(self.ball.x), int(self.ball.y)), self.drag_end)
            self.power_bar.draw(self.screen)
        
        self.particle_system.draw(self.screen)
        for popup in self.score_popups:
            popup.draw(self.screen)
        for hint in self.hint_messages:
            hint.draw(self.screen, config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT - 200)
        
        self.draw_hud()
        
        if self.state in [GameState.PLAYING_CAMPAIGN, GameState.PLAYING_TIME]:
            self.game_buttons['pause'].draw(self.screen)
    
    def draw_hud(self):
        hud_x = 20
        hud_y = 20
        line_height = 35
        
        score_text = self.font_medium.render(f"得分: {self.score}", True, (255, 215, 0))
        self.screen.blit(score_text, (hud_x, hud_y))
        
        if self.game_mode == GameMode.CAMPAIGN:
            level_text = self.font_small.render(f"关卡: {self.current_level}/{config.MAX_LEVELS}", True, config.TEXT_COLOR)
            self.screen.blit(level_text, (hud_x, hud_y + line_height))
            
            made_text = self.font_small.render(f"进球: {self.balls_made}/{config.BALLS_TO_PASS}", True, config.TEXT_COLOR)
            self.screen.blit(made_text, (hud_x, hud_y + line_height * 2))
            
            misses_text = self.font_small.render(f"失误: {self.misses}/{config.MAX_MISSES}", True, 
                                                 (255, 100, 100) if self.misses >= 2 else config.TEXT_COLOR)
            self.screen.blit(misses_text, (hud_x, hud_y + line_height * 3))
            
            if self.hoop:
                dist_name = {'short': '近距离', 'mid': '中距离', 'long': '远距离'}
                dist_text = self.font_small.render(f"距离: {dist_name.get(self.hoop.distance_type, self.hoop.distance_type)} ({self.hoop.points}分)", True, config.TEXT_COLOR)
                self.screen.blit(dist_text, (hud_x, hud_y + line_height * 4))
        
        elif self.game_mode == GameMode.TIME:
            time_color = (255, 100, 100) if self.time_left < 10 else config.TEXT_COLOR
            time_text = self.font_medium.render(f"时间: {int(self.time_left)}秒", True, time_color)
            self.screen.blit(time_text, (hud_x, hud_y + line_height))
            
            if self.hoop:
                dist_name = {'short': '近距离', 'mid': '中距离', 'long': '远距离'}
                dist_text = self.font_small.render(f"篮筐: {dist_name.get(self.hoop.distance_type, self.hoop.distance_type)} ({self.hoop.points}分)", True, config.TEXT_COLOR)
                self.screen.blit(dist_text, (hud_x, hud_y + line_height * 2))
    
    def draw_pause_overlay(self):
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        title = self.font_large.render("游戏暂停", True, config.TEXT_COLOR)
        title_rect = title.get_rect(center=(config.SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        for btn in self.pause_buttons.values():
            btn.draw(self.screen)
    
    def draw_gameover(self):
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        if self.game_mode == GameMode.CAMPAIGN:
            if self.balls_made >= config.BALLS_TO_PASS:
                title = self.font_large.render("🎉 关卡完成!", True, (0, 255, 0))
            else:
                title = self.font_large.render("💔 挑战失败", True, (255, 100, 100))
        else:
            title = self.font_large.render("⏰ 时间到!", True, (255, 215, 0))
        
        title_rect = title.get_rect(center=(config.SCREEN_WIDTH // 2, 120))
        self.screen.blit(title, title_rect)
        
        score_text = self.font_medium.render(f"最终得分: {self.score}", True, (255, 215, 0))
        score_rect = score_text.get_rect(center=(config.SCREEN_WIDTH // 2, 200))
        self.screen.blit(score_text, score_rect)
        
        if self.game_mode == GameMode.CAMPAIGN:
            if self.balls_made >= config.BALLS_TO_PASS:
                if self.current_level < config.MAX_LEVELS:
                    unlock_text = self.font_small.render(f"已解锁第 {self.current_level + 1} 关!", True, (0, 255, 0))
                    unlock_rect = unlock_text.get_rect(center=(config.SCREEN_WIDTH // 2, 260))
                    self.screen.blit(unlock_text, unlock_rect)
                else:
                    win_text = self.font_small.render("恭喜通关全部关卡!", True, (255, 215, 0))
                    win_rect = win_text.get_rect(center=(config.SCREEN_WIDTH // 2, 260))
                    self.screen.blit(win_text, win_rect)
        
        if self.game_mode == GameMode.TIME:
            name_hint = self.font_small.render("输入你的名字保存分数:", True, config.TEXT_COLOR)
            hint_rect = name_hint.get_rect(center=(config.SCREEN_WIDTH // 2, 330))
            self.screen.blit(name_hint, hint_rect)
            
            self.name_input.draw(self.screen)
            
            if self.name_input.text:
                submit_hint = self.font_small.render("按 Enter 确认", True, (150, 255, 150))
                submit_rect = submit_hint.get_rect(center=(config.SCREEN_WIDTH // 2, 450))
                self.screen.blit(submit_hint, submit_rect)
        
        for btn in self.gameover_buttons.values():
            btn.draw(self.screen)
    
    def draw_leaderboard(self):
        title = self.font_large.render("🏆 排行榜", True, (255, 215, 0))
        title_rect = title.get_rect(center=(config.SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        scores = self.data_manager.get_top_scores(5)
        
        if not scores:
            empty_text = self.font_medium.render("暂无记录", True, (150, 150, 150))
            empty_rect = empty_text.get_rect(center=(config.SCREEN_WIDTH // 2, 250))
            self.screen.blit(empty_text, empty_rect)
        else:
            medals = ['🥇', '🥈', '🥉', '4️⃣', '5️⃣']
            for i, entry in enumerate(scores):
                y_pos = 180 + i * 60
                
                medal_text = self.font_medium.render(medals[i], True, config.TEXT_COLOR)
                self.screen.blit(medal_text, (250, y_pos))
                
                name_text = self.font_medium.render(entry['name'], True, config.TEXT_COLOR)
                self.screen.blit(name_text, (350, y_pos))
                
                score_text = self.font_medium.render(f"{entry['score']} 分", True, (255, 215, 0))
                self.screen.blit(score_text, (650, y_pos))
        
        for btn in self.leaderboard_buttons.values():
            btn.draw(self.screen)
    
    def draw_skin_select(self):
        title = self.font_large.render("选择篮球皮肤", True, config.TEXT_COLOR)
        title_rect = title.get_rect(center=(config.SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        preview_y = 200
        for i, skin in enumerate(config.BALL_SKINS):
            x = 290 + i * 200
            
            pygame.draw.circle(self.screen, skin['color'], (x, preview_y), 40)
            pygame.draw.circle(self.screen, skin['outline'], (x, preview_y), 40, 4)
            pygame.draw.line(self.screen, skin['outline'], (x, preview_y - 40), (x, preview_y + 40), 2)
            pygame.draw.line(self.screen, skin['outline'], (x - 40, preview_y), (x + 40, preview_y), 2)
            
            if i == self.data_manager.settings['current_skin']:
                pygame.draw.rect(self.screen, (0, 255, 0), (x - 55, preview_y - 55, 110, 110), 3)
        
        for key, btn in self.skin_buttons.items():
            if key.startswith('skin_'):
                skin_idx = int(key.split('_')[1])
                if skin_idx == self.data_manager.settings['current_skin']:
                    original_rect = btn.rect.copy()
                    pygame.draw.rect(self.screen, (0, 255, 0), 
                                    (original_rect.x - 3, original_rect.y - 3, 
                                     original_rect.width + 6, original_rect.height + 6), 3)
            btn.draw(self.screen)
    
    def draw_settings(self):
        title = self.font_large.render("设置", True, config.TEXT_COLOR)
        title_rect = title.get_rect(center=(config.SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        for btn in self.settings_buttons.values():
            btn.draw(self.screen)
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.update_timer()
            self.draw()
            self.clock.tick(config.FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == '__main__':
    game = BasketballGame()
    game.run()
