# utils/progress_tracker.py
import time
from datetime import datetime

class ProgressTracker:
    def __init__(self, total_items):
        self.total_items = total_items
        self.completed_items = 0
        self.start_time = datetime.now()
    
    def update(self, item_name):
        self.completed_items += 1
        elapsed = (datetime.now() - self.start_time).total_seconds()
        remaining = (elapsed / self.completed_items) * (self.total_items - self.completed_items)
        
        print(f"📊 Progress: {self.completed_items}/{self.total_items} ")
        print(f"   ⏱️ Elapsed: {elapsed:.1f}s | Remaining: {remaining:.1f}s")
        print(f"   ✅ Completed: {item_name}")
        