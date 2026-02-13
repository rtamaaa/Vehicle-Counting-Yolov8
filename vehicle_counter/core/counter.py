"""
Vehicle Counter Module
Counts vehicles crossing a line with direction detection.
"""

import time
from datetime import datetime
from collections import defaultdict
from typing import Dict, List, Any, Optional, Set, Tuple


class VehicleCounter:
    """
    Vehicle counter with line crossing detection.
    
    Tracks vehicles crossing a horizontal line and determines
    direction (up/down) based on movement.
    """
    
    def __init__(self, line_position: float = 0.5, save_interval: int = 60):
        """
        Initialize counter.
        
        Args:
            line_position: Counting line position (0.0-1.0, relative to frame height)
            save_interval: Interval in seconds for batch saving
        """
        self.line_position = line_position
        self.save_interval = save_interval
        
        # Counts per vehicle class
        self.counts: Dict[str, Dict[str, int]] = defaultdict(lambda: {'up': 0, 'down': 0})
        
        # Track history for direction detection
        self.track_history: Dict[int, List[int]] = {}  # track_id -> [y positions]
        
        # Set of counted track IDs to prevent double counting
        self.counted_ids: Set[Tuple[int, str]] = set()  # (track_id, direction)
        
        # Timing
        self.last_save_time = time.time()
        self.pending_counts: Dict[str, Dict[str, int]] = defaultdict(lambda: {'up': 0, 'down': 0})
    
    def update(self, detections: List[Dict[str, Any]], frame_height: int) -> Dict[str, Any]:
        """
        Update counts with new detections.
        
        Args:
            detections: List of detection dicts from detector
            frame_height: Height of video frame
        
        Returns:
            Dict with current counts and any new crossings
        """
        line_y = int(frame_height * self.line_position)
        new_crossings = []
        
        for det in detections:
            track_id = det.get('track_id')
            if track_id is None:
                continue
            
            class_name = det.get('class_name', 'Unknown')
            center_y = det['center'][1]
            
            # Update track history
            if track_id not in self.track_history:
                self.track_history[track_id] = []
            
            self.track_history[track_id].append(center_y)
            
            # Keep only last 5 positions
            if len(self.track_history[track_id]) > 5:
                self.track_history[track_id].pop(0)
            
            # Need at least 2 positions to detect crossing
            if len(self.track_history[track_id]) < 2:
                continue
            
            # Check for line crossing
            prev_y = self.track_history[track_id][-2]
            curr_y = self.track_history[track_id][-1]
            
            direction = None
            
            # Crossed UP (from below to above)
            if prev_y > line_y and curr_y <= line_y:
                direction = 'up'
            # Crossed DOWN (from above to below)
            elif prev_y < line_y and curr_y >= line_y:
                direction = 'down'
            
            if direction:
                key = (track_id, direction)
                if key not in self.counted_ids:
                    self.counted_ids.add(key)
                    self.counts[class_name][direction] += 1
                    self.pending_counts[class_name][direction] += 1
                    
                    new_crossings.append({
                        'track_id': track_id,
                        'class': class_name,
                        'direction': direction,
                        'timestamp': datetime.now().isoformat()
                    })
                    
                    print(f"🚗 {class_name} #{track_id} → {direction.upper()}")
        
        return {
            'counts': dict(self.counts),
            'new_crossings': new_crossings,
            'line_y': line_y
        }
    
    def get_counts(self) -> Dict[str, Dict[str, int]]:
        """Get current counts"""
        return dict(self.counts)
    
    def get_totals(self) -> Dict[str, int]:
        """Get total counts"""
        total_up = sum(c['up'] for c in self.counts.values())
        total_down = sum(c['down'] for c in self.counts.values())
        return {
            'up': total_up,
            'down': total_down,
            'total': total_up + total_down
        }
    
    def get_pending_counts(self) -> Dict[str, Dict[str, int]]:
        """Get counts since last save"""
        return dict(self.pending_counts)
    
    def clear_pending(self):
        """Clear pending counts after saving"""
        self.pending_counts.clear()
    
    def should_save(self) -> bool:
        """Check if it's time to save"""
        return time.time() - self.last_save_time >= self.save_interval
    
    def mark_saved(self):
        """Mark as just saved"""
        self.last_save_time = time.time()
        self.clear_pending()
    
    def reset(self):
        """Reset all counts and state"""
        self.counts.clear()
        self.track_history.clear()
        self.counted_ids.clear()
        self.pending_counts.clear()
        self.last_save_time = time.time()
        print("🔄 Counter reset")
    
    def set_line_position(self, position: float):
        """Update line position"""
        self.line_position = max(0.1, min(0.9, position))
    
    def cleanup_old_tracks(self, active_ids: Set[int]):
        """Remove tracks that are no longer active"""
        old_tracks = set(self.track_history.keys()) - active_ids
        for track_id in old_tracks:
            del self.track_history[track_id]
    
    def __repr__(self):
        totals = self.get_totals()
        return f"VehicleCounter(total={totals['total']}, up={totals['up']}, down={totals['down']})"
