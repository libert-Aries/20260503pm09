from enum import Enum

class GameState(Enum):
    MAIN_MENU = 1
    LEVEL_SELECT = 2
    PLAYING_CAMPAIGN = 3
    PLAYING_TIME = 4
    PAUSED = 5
    GAME_OVER = 6
    LEADERBOARD = 7
    SKIN_SELECT = 8
    SETTINGS = 9
