import json
import os
import config

class DataManager:
    def __init__(self):
        self.leaderboard_file = os.path.join(config.DATA_DIR, 'leaderboard.json')
        self.settings_file = os.path.join(config.DATA_DIR, 'settings.json')
        self.unlocked_levels_file = os.path.join(config.DATA_DIR, 'unlocked.json')
        
        self.leaderboard = []
        self.settings = {
            'music_enabled': True,
            'sound_enabled': True,
            'current_skin': 0
        }
        self.unlocked_levels = 1
        
        self.load_all()
    
    def load_all(self):
        self.load_leaderboard()
        self.load_settings()
        self.load_unlocked()
    
    def load_leaderboard(self):
        if os.path.exists(self.leaderboard_file):
            try:
                with open(self.leaderboard_file, 'r') as f:
                    data = json.load(f)
                    self.leaderboard = data.get('scores', [])
            except:
                self.leaderboard = []
        else:
            self.leaderboard = []
    
    def save_leaderboard(self):
        with open(self.leaderboard_file, 'w') as f:
            json.dump({'scores': self.leaderboard}, f)
    
    def add_score(self, name, score, mode='time'):
        entry = {
            'name': name,
            'score': score,
            'mode': mode
        }
        
        if mode == 'time':
            self.leaderboard.append(entry)
            self.leaderboard.sort(key=lambda x: x['score'], reverse=True)
            self.leaderboard = self.leaderboard[:5]
        
        self.save_leaderboard()
    
    def get_top_scores(self, count=5):
        return self.leaderboard[:count]
    
    def load_settings(self):
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    data = json.load(f)
                    self.settings.update(data)
            except:
                pass
    
    def save_settings(self):
        with open(self.settings_file, 'w') as f:
            json.dump(self.settings, f)
    
    def load_unlocked(self):
        if os.path.exists(self.unlocked_levels_file):
            try:
                with open(self.unlocked_levels_file, 'r') as f:
                    data = json.load(f)
                    self.unlocked_levels = data.get('levels', 1)
            except:
                self.unlocked_levels = 1
    
    def save_unlocked(self):
        with open(self.unlocked_levels_file, 'w') as f:
            json.dump({'levels': self.unlocked_levels}, f)
    
    def unlock_level(self, level):
        if level > self.unlocked_levels and level <= config.MAX_LEVELS:
            self.unlocked_levels = level
            self.save_unlocked()
