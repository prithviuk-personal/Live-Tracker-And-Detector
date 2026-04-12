import mido
from engine import RhythmEngine

# Configuration
DEVICE_NAME = 'MPS-10 0'
TARGET_BPM = 120

engine = RhythmEngine(bpm=TARGET_BPM)

print(f"🚀 Live Tracker Active: {DEVICE_NAME}")
print(f"🎯 Target: {TARGET_BPM} BPM")
print("Waiting for first hit to sync...")

try:
    with mido.open_input(DEVICE_NAME) as inport:
        for msg in inport:
            # We only care about Note On events (hitting the pads)
            if msg.type == 'note_on' and msg.velocity > 0:
                result = engine.register_hit()
                
                if result == "SYNCED":
                    print("▶️ Clock Synced! Play along...")
                else:
                    # Clear line and print status
                    print(f"Beat: {result['beat']:<3} | {result['status']:<12} | Drift: {result['drift']:>6.1f}ms")

except KeyboardInterrupt:
    print("\nStopping Tracker...")
except Exception as e:
    print(f"\nError: {e}")