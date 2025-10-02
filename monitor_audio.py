#!/usr/bin/env python3
"""
Real-time audio monitor - shows live audio levels from Stereo Mix
"""

import sounddevice as sd
import numpy as np
import time
import threading

class AudioMonitor:
    def __init__(self):
        self.running = False
        self.device_id = None
        self.find_stereo_mix()
    
    def find_stereo_mix(self):
        """Find Stereo Mix device"""
        devices = sd.query_devices()
        for i, device in enumerate(devices):
            if 'stereo mix' in device['name'].lower():
                self.device_id = i
                print(f"Found Stereo Mix: {device['name']}")
                return
        print("⚠️ Stereo Mix not found!")
        print("Available input devices:")
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                print(f"  {i}: {device['name']}")
    
    def audio_callback(self, indata, frames, time, status):
        """Process audio data in real-time"""
        if status:
            print(f"Audio status: {status}")
        
        # Calculate audio levels
        audio_data = indata[:, 0]  # First channel
        rms = np.sqrt(np.mean(audio_data**2))
        max_val = np.abs(audio_data).max()
        
        # Create visual level meter
        level_bars = int(rms * 1000)  # Scale for display
        max_bars = int(max_val * 1000)
        
        bar_display = "█" * min(level_bars, 50)
        max_display = "█" * min(max_bars, 50)
        
        print(f"\rRMS: {rms:.6f} {'█' * min(int(rms * 1000), 20):<20} | MAX: {max_val:.6f} {'█' * min(int(max_val * 1000), 20):<20}", end="")
        
        # Audio quality indicator
        if rms > 0.05:
            quality = "🔊 LOUD"
        elif rms > 0.01:
            quality = "🔉 GOOD"
        elif rms > 0.001:
            quality = "🔈 QUIET"
        else:
            quality = "🔇 SILENT"
        
        print(f" {quality}", end="")
    
    def start_monitoring(self):
        """Start real-time audio monitoring"""
        if self.device_id is None:
            print("Cannot start monitoring - no Stereo Mix device found")
            return
        
        print(f"\n🎵 Starting audio monitoring...")
        print(f"Device: {sd.query_devices(self.device_id)['name']}")
        print("Play music and watch the levels below:")
        print("Press Ctrl+C to stop\n")
        
        try:
            with sd.InputStream(device=self.device_id,
                              channels=1,
                              samplerate=44100,
                              callback=self.audio_callback):
                print("Monitoring... (Ctrl+C to stop)")
                while True:
                    time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\nMonitoring stopped.")
        except Exception as e:
            print(f"\nError: {e}")

def main():
    print("🎵 Lyrixx Audio Level Monitor 🎵")
    print("This tool shows real-time audio levels from Stereo Mix")
    print("Use this to verify that Stereo Mix is capturing system audio\n")
    
    monitor = AudioMonitor()
    
    if monitor.device_id is not None:
        print("\n📋 Instructions:")
        print("1. Start playing music from any source (Spotify, YouTube, etc.)")
        print("2. Make sure the volume is audible")
        print("3. Watch the live audio levels below")
        print("4. You should see bars moving when music plays\n")
        
        monitor.start_monitoring()
    else:
        print("\n❌ Setup Required:")
        print("1. Follow the WINDOWS_AUDIO_SETUP.md guide")
        print("2. Enable Stereo Mix in Windows Sound settings")
        print("3. Run this script again")

if __name__ == "__main__":
    main()
