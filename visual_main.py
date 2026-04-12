import pygame
import mido
import time
import numpy as np
import sounddevice as sd
from threading import Thread
from engine import RhythmEngine

# --- SETUP ---
engine = RhythmEngine(mode="FIXED", target_bpm=120, subdivision=1)

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
screen = pygame.display.set_mode((800, 450))
pygame.display.set_caption("🥁 Live Rhythm Visualizer")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.SysFont("Arial", 32, bold=True)
font_med = pygame.font.SysFont("Arial", 24)
font_small = pygame.font.SysFont("Arial", 16)

# Colors
BG = (20, 20, 25)
WHITE = (255, 255, 255)
GREEN = (0, 255, 100)
RED = (255, 50, 50)
BLUE = (0, 200, 255)
GRAY = (70, 70, 70)
YELLOW = (255, 200, 0)
PURPLE = (180, 100, 255)
ORANGE = (255, 150, 0)
CYAN = (0, 255, 255)

# --- SYNTHESIZE CLICK SOUND ---
def create_beep(freq, duration=0.05, sample_rate=44100):
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    wave = np.sin(freq * t * 2 * np.pi)
    audio = np.int16(wave * 32767)
    stereo_audio = np.column_stack((audio, audio))
    return pygame.sndarray.make_sound(stereo_audio)

tick_sound = create_beep(880)

# --- SHARED DATA ---
current_drift = 0
current_status = "WAITING"
display_bpm = 120

view_mode = "NEEDLE"       
drift_history = []         
MAX_HISTORY = 30           

inputting_bpm = False      
bpm_input_string = ""      

sub_map = {1: "1/4 Notes", 2: "1/8 Notes", 4: "1/16 Notes"}
current_sub = 1

metronome_on = False
next_click_time = time.time()

# New Audio Input Data
input_source = "MIDI" # Starts on MIDI, press 'A' to toggle to MIC
MIC_THRESHOLD = 0.15  # Volume threshold (0.0 to 1.0). Tweak this if it's too sensitive!
last_mic_hit = 0

# ==========================================
# SHARED ENGINE UPDATE LOGIC
# ==========================================
def process_hit_result(res):
    global current_drift, current_status, display_bpm, drift_history, next_click_time
    if isinstance(res, dict):
        if res["status"] == "LEARNING":
            current_status = res["msg"]
            current_drift = 0
        elif res["status"] == "LOCKED":
            display_bpm = res["bpm"]
            current_status = "BPM LOCKED!"
            current_drift = 0
            next_click_time = time.time()
        elif res["status"] == "SYNCED":
            current_status = "SYNCED"
            current_drift = 0
        elif res["status"] == "TRACKING":
            current_drift = res["drift"]
            current_status = res["timing"]
            display_bpm = res["target"]
            drift_history.append(current_drift)
            if len(drift_history) > MAX_HISTORY:
                drift_history.pop(0)

# ==========================================
# HARDWARE LISTENERS (Running in Background)
# ==========================================
def midi_listener():
    try:
        with mido.open_input('MPS-10 0') as inport:
            for msg in inport:
                if input_source == "MIDI" and msg.type == 'note_on' and msg.velocity > 0:
                    res = engine.register_hit()
                    process_hit_result(res)
    except:
        print("MIDI Device not found! Running without MIDI.")

def audio_listener():
    def audio_callback(indata, frames, time_info, status):
        global last_mic_hit
        if input_source == "MIC":
            # Find the loudest peak in this chunk of audio
            volume = np.max(np.abs(indata))
            current_time = time.time()
            
            # If it crosses the threshold and isn't a double-trigger (100ms cooldown)
            if volume > MIC_THRESHOLD and (current_time - last_mic_hit) > 0.1:
                last_mic_hit = current_time
                res = engine.register_hit()
                process_hit_result(res)
                
    try:
        # Open a low-latency audio stream
        with sd.InputStream(callback=audio_callback, channels=1, samplerate=44100):
            while True:
                time.sleep(0.1)
    except Exception as e:
        print(f"Microphone error: {e}")

Thread(target=midi_listener, daemon=True).start()
Thread(target=audio_listener, daemon=True).start()

# --- MAIN LOOP ---
running = True
while running:
    screen.fill(BG)
    current_time = time.time()
    
    if metronome_on and current_time >= next_click_time:
        tick_sound.play() 
        if engine.start_time is not None and not engine.is_detecting:
            elapsed = current_time - engine.start_time
            beats_passed = int(elapsed / engine.interval)
            next_click_time = engine.start_time + ((beats_passed + 1) * engine.interval)
        else:
            next_click_time = current_time + engine.interval

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if inputting_bpm:
                if event.key == pygame.K_RETURN:
                    if bpm_input_string.isdigit() and int(bpm_input_string) > 0:
                        display_bpm = int(bpm_input_string)
                        engine.reset(mode="FIXED", target_bpm=display_bpm, subdivision=current_sub)
                        drift_history.clear() 
                        current_drift = 0
                        next_click_time = time.time()
                    inputting_bpm = False
                    bpm_input_string = ""
                elif event.key == pygame.K_BACKSPACE:
                    bpm_input_string = bpm_input_string[:-1]
                elif event.key == pygame.K_ESCAPE:
                    inputting_bpm = False
                    bpm_input_string = ""
                elif event.unicode.isdigit():
                    bpm_input_string += event.unicode
                    
            else:
                if event.key == pygame.K_r: 
                    engine.reset(subdivision=current_sub)
                    current_drift = 0
                    drift_history.clear()
                    next_click_time = time.time()
                    current_status = "RESET"
                elif event.key == pygame.K_t: 
                    view_mode = "TIMELINE" if view_mode == "NEEDLE" else "NEEDLE"
                elif event.key == pygame.K_c: 
                    inputting_bpm = True
                    bpm_input_string = ""
                elif event.key == pygame.K_s: 
                    if current_sub == 1: current_sub = 2
                    elif current_sub == 2: current_sub = 4
                    else: current_sub = 1
                    engine.reset(subdivision=current_sub)
                    drift_history.clear()
                    current_drift = 0
                    next_click_time = time.time()
                elif event.key == pygame.K_m: 
                    metronome_on = not metronome_on
                    next_click_time = time.time()
                elif event.key == pygame.K_UP: 
                    display_bpm += 5
                    engine.reset(target_bpm=display_bpm, subdivision=current_sub)
                    drift_history.clear()
                    current_drift = 0
                elif event.key == pygame.K_DOWN: 
                    display_bpm = max(1, display_bpm - 5) 
                    engine.reset(target_bpm=display_bpm, subdivision=current_sub)
                    drift_history.clear()
                    current_drift = 0
                elif event.key == pygame.K_d: 
                    engine.reset(mode="DETECT", subdivision=current_sub)
                    drift_history.clear()
                    current_drift = 0
                    metronome_on = False 
                    current_status = "TAP TEMPO: Play 5 hits"
                    
                # ==========================================
                # NEW AUDIO INPUT TOGGLE
                # ==========================================
                elif event.key == pygame.K_a: 
                    input_source = "MIC" if input_source == "MIDI" else "MIDI"
                    engine.reset(subdivision=current_sub)
                    drift_history.clear()
                    current_drift = 0
                    current_status = f"SWAPPED TO {input_source}"

    # --- DRAW UI ---
    if engine.is_detecting:
        status_color = ORANGE
    elif abs(current_drift) < 20:
        status_color = GREEN
    else:
        status_color = RED

    txt_bpm = font_large.render(f"Target: {display_bpm:.1f} BPM", True, BLUE)
    txt_sub = font_med.render(f"Tracking: {sub_map[current_sub]}", True, PURPLE)
    
    # Input Source and Metronome Display
    txt_source = font_med.render(f"Input: {input_source}", True, CYAN)
    metro_color = GREEN if metronome_on else GRAY
    txt_metro = font_med.render(f"Audio Click: {'ON' if metronome_on else 'OFF'}", True, metro_color)
    
    txt_status = font_large.render(f"{current_status}", True, status_color)
    controls = font_small.render("[D] Detect | [T] View | [C] Set BPM | [S] Div | [M] Click | [A] Mic/Midi | [R] Reset", True, GRAY)
    
    screen.blit(txt_bpm, (20, 20))
    screen.blit(txt_sub, (20, 60))
    screen.blit(txt_source, (20, 100)) # Shows MIC or MIDI
    screen.blit(txt_metro, (180, 100)) # Moved over to fit next to source
    screen.blit(txt_status, (550, 20)) 
    screen.blit(controls, (20, 410))

    if inputting_bpm:
        pygame.draw.rect(screen, YELLOW, (20, 140, 300, 40), 2)
        txt_input = font_med.render(f"Enter BPM: {bpm_input_string}_", True, YELLOW)
        screen.blit(txt_input, (30, 145))

    else:
        txt_drift = font_med.render(f"Drift: {current_drift:+.1f}ms", True, WHITE)
        screen.blit(txt_drift, (600, 60))
        
        if not engine.is_detecting:
            if view_mode == "NEEDLE":
                pygame.draw.line(screen, GRAY, (400, 150), (400, 350), 4) 
                pygame.draw.line(screen, GRAY, (200, 250), (600, 250), 2) 
                needle_x = 400 + (current_drift * 2.5) 
                needle_x = max(200, min(600, needle_x)) 
                color = GREEN if abs(current_drift) < 20 else RED
                pygame.draw.circle(screen, color, (int(needle_x), 250), 20)

            elif view_mode == "TIMELINE":
                pygame.draw.line(screen, GRAY, (100, 250), (700, 250), 2) 
                screen.blit(font_small.render("Late", True, GRAY), (60, 150))
                screen.blit(font_small.render("Early", True, GRAY), (55, 330))
                
                if len(drift_history) > 0:
                    points = []
                    for i, drift in enumerate(reversed(drift_history)):
                        x = 700 - (i * 20) 
                        y = 250 - (drift * 1.5) 
                        y = max(150, min(350, y)) 
                        points.append((x, y))
                        color = GREEN if abs(drift) < 20 else RED
                        pygame.draw.circle(screen, color, (int(x), int(y)), 6)
                    
                    if len(points) > 1:
                        pygame.draw.lines(screen, WHITE, False, points, 2)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()