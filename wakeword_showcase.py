import pyaudio
import numpy as np
import os
import sys
import time
from openwakeword.model import Model

wakewords=["alexa"] # hey_jarvis, hey_mycroft, hey_rhasspy

# Hide ALSA spam
sys.stderr = open(os.devnull, 'w')
# Automatically selecting the pulse input channel index
def find_mic_index():
    p = pyaudio.PyAudio()
    pulse_index, default_index = None, None
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        name = info.get('name', '').lower()
        if info.get('maxInputChannels') > 0:
            if 'pulse' in name: pulse_index = i
            if 'default' in name: default_index = i
    p.terminate()
    return pulse_index if pulse_index is not None else default_index

# Initialize
MIC_INDEX = find_mic_index() # If you want to hardcode, change this value

oww_model = Model(wakeword_models=wakewords, inference_framework="onnx")

FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
CHUNK = 1280 

audio = pyaudio.PyAudio()
mic_stream = audio.open(
    format=FORMAT, channels=CHANNELS, rate=RATE, 
    input=True, frames_per_buffer=CHUNK, input_device_index=MIC_INDEX
)

sys.stderr = sys.__stderr__
print(f"\nWakewords: {wakewords}")
print(f"\nListening (Using index {MIC_INDEX})...")

# --- CONTROL VARIABLES ---
last_detection_time = 0
COOLDOWN = 2.0  # Seconds to ignore the mic after a hit

try:
    while True:
        raw_chunk = mic_stream.read(CHUNK, exception_on_overflow=False)
        audio_int16 = np.frombuffer(raw_chunk, dtype=np.int16)
        
        # 1. Process the audio
        prediction = oww_model.predict(audio_int16)
        
        # 2. Visualization (RMS)
        audio_float = audio_int16.astype(np.float32)
        rms = np.sqrt(np.mean(audio_float**2) + 1e-6)
        meter_level = int(min(rms / 50, 50))
        
        current_time = time.time()
        time_since_hit = current_time - last_detection_time

        # 3. Logic Gate
        if time_since_hit > COOLDOWN:
            # We are outside cooldown, look for a hit
            print(f"Mic Level: {'#' * meter_level}{'-' * (50-meter_level)}", end='\r')
            
            for word, scores in oww_model.prediction_buffer.items():
                if scores[-1] > 0.6:  # Slightly higher threshold
                    print(" " * 80, end='\r')
                    print(f"heard ya! (Score: {scores[-1]:.2f}) - {word}")
                    
                    # LOCK the system
                    last_detection_time = current_time
                    oww_model.reset() # Wipe audio memory
        else:
            # We are inside cooldown, ignore the model scores
            remaining = round(COOLDOWN - time_since_hit, 1)
            print(f"Waiting for buffer to clear... ({remaining}s) {'=' * meter_level}", end='\r')

except KeyboardInterrupt:
    print("\nStopping...")
finally:
    mic_stream.stop_stream()
    mic_stream.close()
    audio.terminate()
