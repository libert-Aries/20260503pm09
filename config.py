import pygame
import os
import sys

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
GRAVITY = 0.4
MAX_POWER = 25
MIN_POWER = 5

COURT_COLOR = (210, 180, 140)
BACKBOARD_COLOR = (255, 255, 255)
HOOP_COLOR = (255, 140, 0)
BALL_COLOR = (255, 140, 0)
BALL_OUTLINE = (139, 69, 19)
TEXT_COLOR = (255, 255, 255)
BG_COLOR = (30, 30, 40)
BUTTON_COLOR = (60, 60, 80)
BUTTON_HOVER = (80, 80, 100)

BALL_RADIUS = 18
HOOP_WIDTH = 80
HOOP_HEIGHT = 10
BACKBOARD_WIDTH = 120
BACKBOARD_HEIGHT = 80

POINTS_SHORT = 10
POINTS_MID = 20
POINTS_LONG = 30

MAX_LEVELS = 10
BALLS_TO_PASS = 5
MAX_MISSES = 3
TIME_LIMIT = 60

ASSETS_DIR = os.path.join(os.path.dirname(__file__), 'assets')
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

BALL_SKINS = [
    {'name': '经典篮球', 'color': (255, 140, 0), 'outline': (139, 69, 19)},
    {'name': '蓝色篮球', 'color': (65, 105, 225), 'outline': (0, 0, 139)},
    {'name': '红色篮球', 'color': (220, 20, 60), 'outline': (139, 0, 0)}
]

def get_system_fonts():
    font_candidates = []
    
    if sys.platform == 'win32':
        windows_fonts = [
            'C:\\Windows\\Fonts\\msyh.ttc',
            'C:\\Windows\\Fonts\\simhei.ttf',
            'C:\\Windows\\Fonts\\simkai.ttf',
            'C:\\Windows\\Fonts\\simsun.ttc',
        ]
        font_candidates.extend(windows_fonts)
    elif sys.platform == 'darwin':
        mac_fonts = [
            '/System/Library/Fonts/PingFang.ttc',
            '/System/Library/Fonts/STHeiti Light.ttc',
        ]
        font_candidates.extend(mac_fonts)
    else:
        linux_fonts = [
            '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
            '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
        ]
        font_candidates.extend(linux_fonts)
    
    return font_candidates

def find_chinese_font():
    for font_path in get_system_fonts():
        if os.path.exists(font_path):
            return font_path
    return None

CHINESE_FONT_PATH = find_chinese_font()

def create_font(size):
    if CHINESE_FONT_PATH:
        try:
            return pygame.font.Font(CHINESE_FONT_PATH, size)
        except:
            pass
    return pygame.font.SysFont('simhei, microsoftyahei, arial', size)

def ensure_dirs():
    if not os.path.exists(ASSETS_DIR):
        os.makedirs(ASSETS_DIR)
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
