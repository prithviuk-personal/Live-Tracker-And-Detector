import time

class RhythmEngine:
    def __init__(self, mode="FIXED", target_bpm=120, subdivision=1):
        self.mode = mode 
        self.target_bpm = target_bpm
        self.subdivision = subdivision # 1 = Quarter, 2 = Eighth, 4 = Sixteenth
        self.interval = 60.0 / (target_bpm * subdivision) if target_bpm else 0
        
        self.start_time = None
        self.last_hit_time = None
        self.hits = 0
        
        self.detection_hits = []
        self.is_detecting = (mode == "DETECT")

    def reset(self, mode=None, target_bpm=None, subdivision=None):
        if mode: self.mode = mode
        if target_bpm: self.target_bpm = target_bpm
        if subdivision: self.subdivision = subdivision
        
        self.interval = 60.0 / (self.target_bpm * self.subdivision) if self.target_bpm else 0
        self.start_time = None
        self.last_hit_time = None
        self.hits = 0
        self.detection_hits = []
        self.is_detecting = (self.mode == "DETECT")

    def register_hit(self):
        current_time = time.time()
        self.hits += 1

        # PHASE 1: DETECT MODE (Learning)
        if self.is_detecting:
            self.detection_hits.append(current_time)
            if len(self.detection_hits) == 1: return {"status": "LEARNING", "msg": "Hit 1..."}
            elif len(self.detection_hits) < 5: return {"status": "LEARNING", "msg": f"Hit {len(self.detection_hits)}..."}
            else:
                gaps = [self.detection_hits[i] - self.detection_hits[i-1] for i in range(1, 5)]
                avg_gap = sum(gaps) / len(gaps)
                
                # Base the detected BPM on the current subdivision target
                self.target_bpm = (60.0 / avg_gap) / self.subdivision
                self.interval = avg_gap
                self.is_detecting = False 
                self.start_time = current_time 
                self.last_hit_time = current_time
                return {"status": "LOCKED", "bpm": self.target_bpm}

        # PHASE 2: TRACKING MODE
        if self.start_time is None:
            self.start_time = current_time
            self.last_hit_time = current_time
            return {"status": "SYNCED"}

        # Calculate Live Speed (adjusted for subdivision so it always reads standard BPM)
        gap = current_time - self.last_hit_time
        live_bpm = (60.0 / gap) / self.subdivision if gap > 0 else 0
        self.last_hit_time = current_time

        # Calculate Drift
        elapsed = current_time - self.start_time
        nearest_beat_idx = round(elapsed / self.interval)
        expected_time = nearest_beat_idx * self.interval
        drift = (elapsed - expected_time) * 1000 
        
        if abs(drift) < 20: timing = "PERFECT"
        elif drift > 0: timing = "LATE"
        else: timing = "EARLY"
            
        return {
            "status": "TRACKING",
            "beat": nearest_beat_idx,
            "drift": drift,
            "timing": timing,
            "live_bpm": live_bpm,
            "target": self.target_bpm
        }