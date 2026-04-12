import mido

print("\n" + "="*40)
print("   MPS-10 DEVICE DISCOVERY")
print("="*40)

try:
    # Explicitly check for the rtmidi backend we just compiled
    input_names = mido.get_input_names()
    
    if not input_names:
        print("❌ No MIDI devices found.")
        print("Check: 1. USB is plugged in. 2. MPS-10 is powered on.")
    else:
        print(f"✅ Found {len(input_names)} MIDI device(s):")
        for i, name in enumerate(input_names):
            print(f" [{i}] {name}")
            
except Exception as e:
    print(f"❌ Error accessing MIDI backend: {e}")

print("="*40 + "\n")