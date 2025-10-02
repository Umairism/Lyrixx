"""
Audio input module for Lyrixx.

Handles microphone and system audio capture using pyaudio or sounddevice,
with audio preprocessing for song recognition.
"""

import asyncio
import logging
import threading
import time
import wave
import io
import numpy as np
from typing import Optional, Callable, Dict, Any, List, Union
from dataclasses import dataclass

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    pyaudio = None

try:
    import sounddevice as sd
    SOUNDDEVICE_AVAILABLE = True
except ImportError:
    SOUNDDEVICE_AVAILABLE = False
    sd = None


@dataclass
class AudioConfig:
    """Audio configuration settings."""
    sample_rate: int = 44100
    chunk_size: int = 1024
    record_duration: int = 10
    input_device: Optional[int] = None
    channels: int = 2
    format_bits: int = 16


class AudioBuffer:
    """Thread-safe audio buffer for storing audio data."""
    
    def __init__(self, max_duration: float = 30.0, sample_rate: int = 44100):
        """
        Initialize audio buffer.
        
        Args:
            max_duration: Maximum duration in seconds to store
            sample_rate: Audio sample rate
        """
        self.max_duration = max_duration
        self.sample_rate = sample_rate
        self.max_samples = int(max_duration * sample_rate)
        
        self._buffer = np.array([], dtype=np.float32)
        self._lock = threading.Lock()
        
    def add_data(self, data: np.ndarray):
        """Add audio data to buffer."""
        with self._lock:
            self._buffer = np.append(self._buffer, data)
            
            # Keep only the last max_samples
            if len(self._buffer) > self.max_samples:
                self._buffer = self._buffer[-self.max_samples:]
    
    def get_recent_data(self, duration: float) -> np.ndarray:
        """Get recent audio data for specified duration."""
        samples_needed = int(duration * self.sample_rate)
        
        with self._lock:
            if len(self._buffer) >= samples_needed:
                return self._buffer[-samples_needed:].copy()
            else:
                return self._buffer.copy()
    
    def clear(self):
        """Clear the buffer."""
        with self._lock:
            self._buffer = np.array([], dtype=np.float32)


class AudioInput:
    """Audio input handler for capturing microphone or system audio."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize audio input.
        
        Args:
            config: Configuration dictionary
        """
        self.logger = logging.getLogger(__name__)
        
        # Parse audio configuration
        audio_config = config.get('audio', {})
        self.config = AudioConfig(
            sample_rate=audio_config.get('sample_rate', 44100),
            chunk_size=audio_config.get('chunk_size', 1024),
            record_duration=audio_config.get('record_duration', 10),
            input_device=audio_config.get('input_device'),
            channels=audio_config.get('channels', 2),
            format_bits=audio_config.get('format_bits', 16)
        )
        
        # Audio processing
        self.audio_buffer = AudioBuffer(30.0, self.config.sample_rate)
        self.is_recording = False
        self.record_thread: Optional[threading.Thread] = None
        
        # Callback for processed audio
        self.audio_callback: Optional[Callable[[np.ndarray], None]] = None
        
        # Choose audio backend
        self.backend = self._choose_backend()
        self._setup_backend()
        
        # Log available devices for debugging
        self._log_available_devices()
    
    def _choose_backend(self) -> str:
        """Choose the best available audio backend."""
        if PYAUDIO_AVAILABLE:
            self.logger.info("Using pyaudio backend")
            return "pyaudio"
        elif SOUNDDEVICE_AVAILABLE:
            self.logger.info("Using sounddevice backend")
            return "sounddevice"
        else:
            raise RuntimeError("No audio backend available. Please install pyaudio or sounddevice")
    
    def _setup_backend(self):
        """Set up the chosen audio backend."""
        if self.backend == "pyaudio":
            self._setup_pyaudio()
        elif self.backend == "sounddevice":
            self._setup_sounddevice()
    
    def _setup_pyaudio(self):
        """Set up PyAudio backend."""
        if not PYAUDIO_AVAILABLE:
            raise RuntimeError("PyAudio not available")
            
        self.pa = pyaudio.PyAudio()
        
        # Find default input device if not specified
        if self.config.input_device is None:
            try:
                # Try to find stereo mix or system audio device
                device_info = self._find_system_audio_device()
                if device_info:
                    self.config.input_device = device_info['index']
                    self.logger.info(f"Found system audio device: {device_info['name']}")
                else:
                    self.config.input_device = self.pa.get_default_input_device_info()['index']
                    self.logger.info("Using default input device (microphone)")
            except Exception as e:
                self.logger.warning(f"Could not find input device: {e}")
                self.config.input_device = 0
    
    def _setup_sounddevice(self):
        """Set up sounddevice backend."""
        if not SOUNDDEVICE_AVAILABLE:
            raise RuntimeError("sounddevice not available")
            
        # Find default input device if not specified
        if self.config.input_device is None:
            try:
                # Try to find system audio device (loopback)
                devices = sd.query_devices()
                for i, device in enumerate(devices):
                    if 'loopback' in device['name'].lower() or 'stereo mix' in device['name'].lower():
                        self.config.input_device = i
                        self.logger.info(f"Found system audio device: {device['name']}")
                        break
                else:
                    self.config.input_device = sd.default.device[0]
                    self.logger.info("Using default input device (microphone)")
            except Exception as e:
                self.logger.warning(f"Could not find input device: {e}")
                self.config.input_device = None
    
    def _find_system_audio_device(self) -> Optional[Dict[str, Any]]:
        """Find system audio device (Stereo Mix, What U Hear, etc.)."""
        if not PYAUDIO_AVAILABLE:
            return None
            
        try:
            device_count = self.pa.get_device_count()
            
            for i in range(device_count):
                device_info = self.pa.get_device_info_by_index(i)
                device_name = device_info['name'].lower()
                
                # Look for common system audio device names
                if any(keyword in device_name for keyword in [
                    'stereo mix', 'what u hear', 'wave out mix', 'sum', 
                    'loopback', 'speakers', 'system audio'
                ]):
                    if device_info['maxInputChannels'] > 0:
                        return device_info
                        
        except Exception as e:
            self.logger.error(f"Error finding system audio device: {e}")
            
        return None
    
    def _log_available_devices(self):
        """Log all available audio devices for debugging."""
        try:
            if self.backend == "pyaudio" and PYAUDIO_AVAILABLE:
                self.logger.info("Available PyAudio input devices:")
                device_count = self.pa.get_device_count()
                for i in range(device_count):
                    device_info = self.pa.get_device_info_by_index(i)
                    if device_info['maxInputChannels'] > 0:
                        self.logger.info(f"  [{i}] {device_info['name']} - "
                                       f"{device_info['maxInputChannels']} channels, "
                                       f"{device_info['defaultSampleRate']}Hz")
                        if i == self.config.input_device:
                            self.logger.info(f"    ^ Selected device")
        except Exception as e:
            self.logger.error(f"Error logging devices: {e}")
    
    def list_audio_devices(self) -> List[Dict[str, Any]]:
        """List available audio input devices."""
        devices = []
        
        try:
            if self.backend == "pyaudio" and PYAUDIO_AVAILABLE:
                device_count = self.pa.get_device_count()
                for i in range(device_count):
                    device_info = self.pa.get_device_info_by_index(i)
                    if device_info['maxInputChannels'] > 0:
                        devices.append({
                            'index': i,
                            'name': device_info['name'],
                            'channels': device_info['maxInputChannels'],
                            'sample_rate': device_info['defaultSampleRate']
                        })
                        
            elif self.backend == "sounddevice" and SOUNDDEVICE_AVAILABLE:
                sd_devices = sd.query_devices()
                for i, device in enumerate(sd_devices):
                    if device['max_input_channels'] > 0:
                        devices.append({
                            'index': i,
                            'name': device['name'],
                            'channels': device['max_input_channels'],
                            'sample_rate': device['default_samplerate']
                        })
                        
        except Exception as e:
            self.logger.error(f"Error listing audio devices: {e}")
            
        return devices
    
    def start_recording(self, callback: Optional[Callable[[np.ndarray], None]] = None):
        """
        Start continuous audio recording.
        
        Args:
            callback: Optional callback function for processed audio chunks
        """
        if self.is_recording:
            self.logger.warning("Recording already in progress")
            return
            
        self.audio_callback = callback
        self.is_recording = True
        
        if self.backend == "pyaudio":
            self.record_thread = threading.Thread(target=self._record_pyaudio, daemon=True)
        elif self.backend == "sounddevice":
            self.record_thread = threading.Thread(target=self._record_sounddevice, daemon=True)
            
        self.record_thread.start()
        self.logger.info("Started audio recording")
    
    def stop_recording(self):
        """Stop audio recording."""
        if not self.is_recording:
            return
            
        self.is_recording = False
        
        if self.record_thread:
            self.record_thread.join(timeout=2.0)
            
        self.logger.info("Stopped audio recording")
    
    def _record_pyaudio(self):
        """Record audio using PyAudio backend."""
        stream = None
        device_to_try = self.config.input_device
        
        # Try selected device first, then fallback to default
        for attempt in range(2):
            try:
                if device_to_try is None:
                    device_to_try = self.pa.get_default_input_device_info()['index']
                
                # Get device info for better compatibility
                device_info = self.pa.get_device_info_by_index(device_to_try)
                supported_sample_rate = int(device_info['defaultSampleRate'])
                max_channels = int(device_info['maxInputChannels'])
                
                # Use device's preferred settings
                actual_sample_rate = min(self.config.sample_rate, supported_sample_rate)
                actual_channels = min(self.config.channels, max_channels, 2)  # Limit to stereo
                
                self.logger.info(f"Trying PyAudio device [{device_to_try}] {device_info['name']}: {actual_sample_rate}Hz, {actual_channels} channels")
                
                stream = self.pa.open(
                    format=pyaudio.paInt16,
                    channels=actual_channels,
                    rate=actual_sample_rate,
                    input=True,
                    input_device_index=device_to_try,
                    frames_per_buffer=self.config.chunk_size,
                    start=False  # Don't start immediately
                )
                
                # Start the stream
                stream.start_stream()
                self.logger.info(f"Successfully opened audio stream on device {device_to_try}")
                break
                
            except Exception as e:
                self.logger.warning(f"Failed to open device {device_to_try}: {e}")
                if stream:
                    try:
                        stream.close()
                    except:
                        pass
                    stream = None
                
                # Try default device on second attempt
                if attempt == 0:
                    try:
                        device_to_try = self.pa.get_default_input_device_info()['index']
                        self.logger.info(f"Falling back to default input device {device_to_try}")
                    except:
                        break
                else:
                    break
        
        if not stream:
            self.logger.error("Could not open any audio device")
            self.is_recording = False
            return
        
        try:
            while self.is_recording:
                try:
                    data = stream.read(self.config.chunk_size, exception_on_overflow=False)
                    
                    # Convert to numpy array
                    audio_data = np.frombuffer(data, dtype=np.int16)
                    
                    # Convert to float32 and normalize
                    audio_data = audio_data.astype(np.float32) / 32768.0
                    
                    # Reshape for multi-channel audio
                    if actual_channels > 1:
                        audio_data = audio_data.reshape(-1, actual_channels)
                        # Convert to mono by averaging channels
                        audio_data = np.mean(audio_data, axis=1)
                    
                    # Add to buffer
                    self.audio_buffer.add_data(audio_data)
                    
                    # Call callback if provided
                    if self.audio_callback:
                        self.audio_callback(audio_data)
                        
                except Exception as e:
                    self.logger.error(f"Error reading audio data: {e}")
                    time.sleep(0.1)
                    
            stream.stop_stream()
            stream.close()
            
        except Exception as e:
            self.logger.error(f"Error in PyAudio recording: {e}")
            self.is_recording = False
    
    def _record_sounddevice(self):
        """Record audio using sounddevice backend."""
        try:
            def audio_callback(indata, frames, time, status):
                if status:
                    self.logger.warning(f"Audio callback status: {status}")
                
                # Convert to float32 and flatten if stereo
                audio_data = indata.flatten().astype(np.float32)
                
                # Add to buffer
                self.audio_buffer.add_data(audio_data)
                
                # Call user callback if provided
                if self.audio_callback:
                    self.audio_callback(audio_data)
            
            with sd.InputStream(
                device=self.config.input_device,
                channels=self.config.channels,
                samplerate=self.config.sample_rate,
                blocksize=self.config.chunk_size,
                callback=audio_callback
            ):
                while self.is_recording:
                    time.sleep(0.1)
                    
        except Exception as e:
            self.logger.error(f"Error in sounddevice recording: {e}")
            self.is_recording = False
    
    def get_audio_sample(self, duration: Optional[float] = None) -> Optional[np.ndarray]:
        """
        Get audio sample for song recognition.
        
        Args:
            duration: Duration in seconds (uses config default if None)
            
        Returns:
            Audio data as numpy array or None if not available
        """
        if duration is None:
            duration = self.config.record_duration
            
        audio_data = self.audio_buffer.get_recent_data(duration)
        
        if len(audio_data) > 0:
            return audio_data
        else:
            self.logger.warning("No audio data available")
            return None
    
    def save_audio_sample(self, filename: str, duration: Optional[float] = None) -> bool:
        """
        Save recent audio sample to WAV file.
        
        Args:
            filename: Output filename
            duration: Duration in seconds to save
            
        Returns:
            True if successful, False otherwise
        """
        try:
            audio_data = self.get_audio_sample(duration)
            if audio_data is None:
                return False
                
            # Convert to int16 for WAV format
            audio_int16 = (audio_data * 32767).astype(np.int16)
            
            with wave.open(filename, 'wb') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(self.config.sample_rate)
                wav_file.writeframes(audio_int16.tobytes())
                
            self.logger.info(f"Saved audio sample to {filename}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving audio sample: {e}")
            return False
    
    def cleanup(self):
        """Clean up audio resources."""
        self.stop_recording()
        
        if self.backend == "pyaudio" and hasattr(self, 'pa'):
            try:
                self.pa.terminate()
            except Exception as e:
                self.logger.error(f"Error terminating PyAudio: {e}")


# Test and debugging functions
if __name__ == "__main__":
    # Example usage
    config = {
        'audio': {
            'sample_rate': 44100,
            'chunk_size': 1024,
            'record_duration': 10,
            'input_device': None
        }
    }
    
    def audio_callback(data):
        # Process audio data here
        rms = np.sqrt(np.mean(data**2))
        if rms > 0.01:  # Only print if there's significant audio
            print(f"Audio level: {rms:.4f}")
    
    audio_input = AudioInput(config)
    
    # List available devices
    print("Available audio devices:")
    devices = audio_input.list_audio_devices()
    for device in devices:
        print(f"  {device['index']}: {device['name']} ({device['channels']} channels)")
    
    # Start recording (uncomment to test)
    # audio_input.start_recording(audio_callback)
    # time.sleep(10)
    # audio_input.stop_recording()
    # audio_input.cleanup()
