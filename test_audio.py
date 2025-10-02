#!/usr/bin/env python3
"""
Simple audio test - check if we're actually capturing audio from system
"""

import sounddevice as sd
import numpy as np
import time

def list_audio_devices():
    """List all available audio devices"""
    print("=== Available Audio Devices ===")
    devices = sd.query_devices()
    for i, device in enumerate(devices):
        print(f"{i}: {device['name']} - {device['max_input_channels']} in, {device['max_output_channels']} out")
    print()

def test_audio_capture(device_name=None, duration=5):
    """Test audio capture from specified device"""
    try:
        # Find device
        if device_name:
            devices = sd.query_devices()
            device_id = None
            for i, device in enumerate(devices):
                if device_name.lower() in device['name'].lower():
                    device_id = i
                    break
            if device_id is None:
                print(f"Device '{device_name}' not found!")
                return
        else:
            device_id = None
        
        print(f"Recording {duration} seconds of audio...")
        if device_id:
            print(f"Using device: {sd.query_devices(device_id)['name']}")
        
        # Record audio
        samplerate = 44100
        recording = sd.rec(int(duration * samplerate), 
                          samplerate=samplerate, 
                          channels=1, 
                          device=device_id)
        sd.wait()
        
        # Analyze audio
        audio_data = recording.flatten()
        rms = np.sqrt(np.mean(audio_data**2))
        max_val = np.abs(audio_data).max()
        
        print(f"\n=== Audio Analysis ===")
        print(f"Duration: {duration} seconds")
        print(f"Sample rate: {samplerate} Hz")
        print(f"Samples: {len(audio_data)}")
        print(f"RMS level: {rms:.6f}")
        print(f"Max amplitude: {max_val:.6f}")
        print(f"Dynamic range: {audio_data.min():.6f} to {audio_data.max():.6f}")
        
        # Audio quality assessment
        if rms < 0.001:
            print("⚠️  VERY QUIET - Almost no audio detected")
        elif rms < 0.01:
            print("⚠️  QUIET - Low audio level detected")
        elif rms < 0.05:
            print("✓ MODERATE - Reasonable audio level")
        else:
            print("✓ LOUD - Good audio level")
        
        # Check for music-like content
        # Simple spectral analysis
        fft = np.fft.fft(audio_data)
        freqs = np.fft.fftfreq(len(audio_data), 1/samplerate)
        magnitude = np.abs(fft)
        
        # Check energy in different frequency bands
        low_freq = np.sum(magnitude[(freqs >= 60) & (freqs <= 250)])
        mid_freq = np.sum(magnitude[(freqs >= 250) & (freqs <= 4000)])
        high_freq = np.sum(magnitude[(freqs >= 4000) & (freqs <= 8000)])
        
        total_energy = low_freq + mid_freq + high_freq
        if total_energy > 0:
            print(f"\n=== Frequency Analysis ===")
            print(f"Low (60-250 Hz): {low_freq/total_energy*100:.1f}%")
            print(f"Mid (250-4000 Hz): {mid_freq/total_energy*100:.1f}%")
            print(f"High (4000-8000 Hz): {high_freq/total_energy*100:.1f}%")
            
            if mid_freq > low_freq and mid_freq > high_freq:
                print("✓ MUSIC-LIKE - Good frequency distribution for music")
            else:
                print("⚠️  NON-MUSIC - Frequency distribution doesn't look like music")
        
        return audio_data, rms, max_val
        
    except Exception as e:
        print(f"Error during audio capture: {e}")
        return None, 0, 0

def main():
    """Main test function"""
    print("🎵 Lyrixx Audio Capture Test 🎵\n")
    
    # List devices
    list_audio_devices()
    
    # Test default device
    print("=== Testing Default Audio Device ===")
    test_audio_capture(duration=3)
    
    # Test Stereo Mix specifically
    print("\n=== Testing Stereo Mix ===")
    test_audio_capture("Stereo Mix", duration=3)
    
    print("\n=== Recommendations ===")
    print("1. Play music LOUDLY while running this test")
    print("2. Make sure 'Stereo Mix' is enabled in Windows Sound settings")
    print("3. Check that Stereo Mix is set as recording device")
    print("4. If Stereo Mix shows very low levels, try a different audio source")

if __name__ == "__main__":
    main()
