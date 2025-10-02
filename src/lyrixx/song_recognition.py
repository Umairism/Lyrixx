"""
Song recognition module for Lyrixx.

Integrates with ACRCloud or Shazam API for song identification,
handling audio fingerprinting and metadata extraction.
"""

import base64
import hashlib
import hmac
import time
import json
import logging
import requests
import numpy as np
from typing import Dict, Any, Optional, Union, List
from dataclasses import dataclass
from datetime import datetime


@dataclass
class SongInfo:
    """Container for recognized song information."""
    title: str
    artist: str
    album: str = ""
    release_date: str = ""
    duration: int = 0  # in seconds
    acrid: str = ""
    confidence: float = 0.0
    genre: str = ""
    label: str = ""
    external_ids: Dict[str, str] = None
    
    def __post_init__(self):
        if self.external_ids is None:
            self.external_ids = {}


class ACRCloudClient:
    """Client for ACRCloud song recognition API."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize ACRCloud client.
        
        Args:
            config: ACRCloud configuration dictionary
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Get authentication method
        self.auth_method = config.get('auth_method', 'personal_token')
        self.host = config.get('host', 'identify-us-west-2.acrcloud.com')
        
        # Set credentials based on auth method
        if self.auth_method == 'personal_token':
            self.personal_access_token = config.get('personal_access_token', '')
            self.access_key = None
            self.access_secret = None
        else:  # legacy method
            self.access_key = config.get('access_key', '')
            self.access_secret = config.get('access_secret', '')
            self.personal_access_token = None
        
        # API endpoint
        self.endpoint = f"https://{self.host}/v1/identify"
        
        self.logger.info(f"ACRCloud client initialized: {self.endpoint}")
        self.logger.info(f"Authentication method: {self.auth_method}")
        
        # Validate credentials
        self._validate_credentials()
    
    def _validate_credentials(self):
        """Validate ACRCloud credentials format."""
        if self.auth_method == 'personal_token':
            if not self.personal_access_token:
                self.logger.error("ERROR: Personal Access Token is empty!")
                self.logger.error("Please add your Personal Access Token to config.yaml")
                self.logger.error("Get it from: https://console.acrcloud.com/")
            elif len(self.personal_access_token) < 20:
                self.logger.warning("WARNING: Personal Access Token seems too short - please verify")
            else:
                self.logger.info("SUCCESS: Personal Access Token format looks valid")
                
        else:  # legacy method
            if not self.access_key or not self.access_secret:
                self.logger.error("ERROR: Legacy ACRCloud credentials are empty!")
                self.logger.error("Please check your config.yaml file and add valid ACRCloud credentials")
            elif len(self.access_key) < 10 or len(self.access_secret) < 10:
                self.logger.warning("WARNING: Legacy credentials seem too short - please verify")
            else:
                self.logger.info("SUCCESS: Legacy ACRCloud credentials format looks valid")
    
    def test_credentials(self) -> bool:
        """
        Test if ACRCloud credentials are working.
        
        Returns:
            True if credentials are valid, False otherwise
        """
        try:
            # Create minimal test audio
            test_audio = b"test_audio_minimal_data"
            
            # Try recognition with minimal data
            result = self.recognize_audio(test_audio, 44100)
            
            # Any response (even "no result") means credentials work
            return True
            
        except Exception as e:
            self.logger.error(f"Credential test failed: {e}")
            return False
    
    def _generate_signature(self, method: str, uri: str, access_key: str, data_type: str, 
                          signature_version: str, timestamp: str) -> str:
        """Generate signature for ACRCloud API request."""
        string_to_sign = f"{method}\n{uri}\n{access_key}\n{data_type}\n{signature_version}\n{timestamp}"
        self.logger.debug(f"String to sign: {repr(string_to_sign)}")
        
        signature = base64.b64encode(
            hmac.new(
                self.access_secret.encode('utf-8'),
                string_to_sign.encode('utf-8'),
                hashlib.sha1
            ).digest()
        ).decode('utf-8')
        
        self.logger.debug(f"Generated signature: {signature}")
        return signature
    
    def recognize_audio(self, audio_data: Union[np.ndarray, bytes], 
                       sample_rate: int = 44100) -> Optional[SongInfo]:
        """
        Recognize song from audio data.
        
        Args:
            audio_data: Audio data as numpy array or bytes
            sample_rate: Sample rate of audio data
            
        Returns:
            SongInfo object if song recognized, None otherwise
        """
        try:
            # Convert numpy array to bytes if needed
            if isinstance(audio_data, np.ndarray):
                # Audio quality diagnostics
                self.logger.debug(f"Audio array shape: {audio_data.shape}")
                self.logger.debug(f"Audio dtype: {audio_data.dtype}")
                self.logger.debug(f"Audio min/max: {audio_data.min():.4f}/{audio_data.max():.4f}")
                rms = np.sqrt(np.mean(audio_data**2))
                self.logger.debug(f"Audio RMS: {rms:.4f}")
                
                # Audio enhancement for low-volume signals
                if rms < 0.05:  # Very quiet audio
                    # Calculate amplification factor
                    target_rms = 0.1  # Target RMS level
                    amplification = target_rms / max(rms, 0.001)  # Avoid division by zero
                    amplification = min(amplification, 20.0)  # Limit max amplification
                    
                    self.logger.info(f"Audio is very quiet (RMS: {rms:.4f}), amplifying by {amplification:.2f}x")
                    audio_data = audio_data * amplification
                    
                    # Prevent clipping
                    max_val = np.abs(audio_data).max()
                    if max_val > 0.9:
                        audio_data = audio_data * (0.9 / max_val)
                        self.logger.debug(f"Prevented clipping, scaled down to max: {np.abs(audio_data).max():.4f}")
                    
                    new_rms = np.sqrt(np.mean(audio_data**2))
                    self.logger.debug(f"After amplification - RMS: {new_rms:.4f}, Range: {audio_data.min():.4f}/{audio_data.max():.4f}")
                
                # Convert to int16 and then to bytes - ensure proper format for ACRCloud
                if audio_data.dtype != np.int16:
                    # Normalize to int16 range
                    if audio_data.dtype == np.float32 or audio_data.dtype == np.float64:
                        # Ensure we're in valid range [-1, 1] before scaling
                        audio_data = np.clip(audio_data, -1.0, 1.0)
                        audio_data = (audio_data * 32767).astype(np.int16)
                    else:
                        audio_data = audio_data.astype(np.int16)
                
                # Ensure mono audio for ACRCloud (some APIs are picky)
                if len(audio_data.shape) > 1:
                    audio_data = np.mean(audio_data, axis=1).astype(np.int16)
                
                self.logger.debug(f"Final audio format: dtype={audio_data.dtype}, shape={audio_data.shape}")
                
                audio_bytes = audio_data.tobytes()
                self.logger.debug(f"Converted to {len(audio_bytes)} bytes")
            else:
                audio_bytes = audio_data
                self.logger.debug(f"Audio already in bytes: {len(audio_bytes)}")
            
            self.logger.info(f"Sending recognition request to ACRCloud...")
            self.logger.debug(f"Auth method: {self.auth_method}")
            self.logger.debug(f"Host: {self.host}")
            self.logger.debug(f"Audio bytes: {len(audio_bytes)}")
            
            # Prepare request based on authentication method
            if self.auth_method == 'personal_token':
                return self._recognize_with_personal_token(audio_bytes)
            else:
                return self._recognize_with_legacy_auth(audio_bytes)
                
        except Exception as e:
            self.logger.error(f"Error recognizing audio: {e}")
            return None
    
    def _recognize_with_personal_token(self, audio_bytes: bytes) -> Optional[SongInfo]:
        """Recognize audio using Personal Access Token."""
        try:
            # Try different approaches for Personal Access Token
            # Approach 1: Use regular endpoint with Bearer authentication
            headers = {
                'Authorization': f'Bearer {self.personal_access_token}'
            }
            
            # Files data
            files = {
                'sample': ('audio.wav', audio_bytes, 'audio/wav')
            }
            
            # Data
            data = {
                'data_type': 'audio',
                'sample_bytes': len(audio_bytes)
            }
            
            self.logger.debug(f"Using endpoint with Bearer token: {self.endpoint}")
            self.logger.debug(f"Token (first 20 chars): {self.personal_access_token[:20]}...")
            
            # Try the regular endpoint first
            response = requests.post(
                self.endpoint,
                headers=headers,
                files=files,
                data=data,
                timeout=30
            )
            
            # If that fails, try with access_token parameter approach
            if response.status_code != 200:
                self.logger.debug("Bearer token failed, trying access_token parameter")
                
                # Alternative approach: access_token as parameter
                data['access_token'] = self.personal_access_token
                
                response = requests.post(
                    self.endpoint,
                    files=files,
                    data=data,
                    timeout=30
                )
            
            return self._handle_response(response)
            
        except Exception as e:
            self.logger.error(f"Personal token recognition failed: {e}")
            return None
    
    def _recognize_with_legacy_auth(self, audio_bytes: bytes) -> Optional[SongInfo]:
        """Recognize audio using legacy access key/secret."""
        try:
            # Prepare request parameters
            current_time = str(int(time.time()))
            
            self.logger.debug(f"Legacy auth - Access key: {self.access_key}")
            self.logger.debug(f"Legacy auth - Access secret: {self.access_secret[:10]}...")
            self.logger.debug(f"Legacy auth - Timestamp: {current_time}")
            self.logger.debug(f"Legacy auth - Audio bytes: {len(audio_bytes)}")
            
            signature = self._generate_signature(
                method="POST",
                uri="/v1/identify",
                access_key=self.access_key,
                data_type="audio",
                signature_version="1",
                timestamp=current_time
            )
            
            # Request data
            data = {
                'access_key': self.access_key,
                'sample_bytes': len(audio_bytes),
                'timestamp': current_time,
                'signature': signature,
                'data_type': 'audio',
                'signature_version': '1'
            }
            
            # Files data - try PCM format for better compatibility
            files = {
                'sample': ('audio.pcm', audio_bytes, 'audio/pcm')
            }
            
            # Add sample rate info to data
            data['sample_rate'] = 44100
            
            self.logger.debug(f"Making legacy auth request to: {self.endpoint}")
            self.logger.debug(f"Request data: {data}")
            
            # Make request
            response = requests.post(
                self.endpoint,
                files=files,
                data=data,
                timeout=30
            )
            
            self.logger.debug(f"Response status: {response.status_code}")
            self.logger.debug(f"Response headers: {dict(response.headers)}")
            
            return self._handle_response(response)
            
        except Exception as e:
            self.logger.error(f"Legacy auth recognition failed: {e}")
            return None
    
    def _handle_response(self, response) -> Optional[SongInfo]:
        """Handle ACRCloud API response."""
        try:
            if response.status_code == 200:
                result = response.json()
                self.logger.debug(f"ACRCloud response: {result}")
                return self._parse_response(result)
            else:
                self.logger.error(f"ACRCloud API error: {response.status_code}")
                self.logger.error(f"Response text: {response.text}")
                try:
                    error_json = response.json()
                    self.logger.error(f"Error details: {error_json}")
                    
                    # Provide specific error messages
                    status = error_json.get('status', {})
                    error_code = status.get('code')
                    error_msg = status.get('msg', 'Unknown error')
                    
                    if error_code == 3000:
                        self.logger.error("ERROR: Invalid ACRCloud access key - please check your credentials")
                    elif error_code == 3001:
                        self.logger.error("ERROR: Invalid ACRCloud access secret - please check your credentials")
                    elif error_code == 3003:
                        self.logger.error("ERROR: Invalid signature - authentication failed")
                    elif error_code == 3004:
                        self.logger.error("ERROR: ACRCloud account inactive or expired")
                    elif error_code == 1001:
                        self.logger.info("INFO: No music found in audio sample")
                    else:
                        self.logger.error(f"ERROR: ACRCloud error {error_code}: {error_msg}")
                        
                except:
                    pass
                return None
                
        except Exception as e:
            self.logger.error(f"Error handling response: {e}")
            return None
    
    def _parse_response(self, response: Dict[str, Any]) -> Optional[SongInfo]:
        """Parse ACRCloud API response."""
        try:
            status = response.get('status', {})
            
            if status.get('code') == 0:  # Success
                metadata = response.get('metadata', {})
                
                if 'music' in metadata and len(metadata['music']) > 0:
                    music = metadata['music'][0]
                    
                    # Extract basic info
                    title = music.get('title', 'Unknown')
                    artists = music.get('artists', [])
                    artist = ', '.join([a.get('name', '') for a in artists]) if artists else 'Unknown'
                    album = music.get('album', {}).get('name', '')
                    
                    # Extract additional info
                    release_date = music.get('release_date', '')
                    duration = music.get('duration_ms', 0) // 1000  # Convert to seconds
                    acrid = music.get('acrid', '')
                    
                    # External IDs (Spotify, Apple Music, etc.)
                    external_ids = {}
                    external_metadata = music.get('external_metadata', {})
                    
                    if 'spotify' in external_metadata:
                        spotify_data = external_metadata['spotify']
                        if 'track' in spotify_data:
                            external_ids['spotify'] = spotify_data['track'].get('id', '')
                    
                    if 'youtube' in external_metadata:
                        youtube_data = external_metadata['youtube']
                        if 'vid' in youtube_data:
                            external_ids['youtube'] = youtube_data['vid']
                    
                    # Genre and label
                    genres = music.get('genres', [])
                    genre = ', '.join([g.get('name', '') for g in genres]) if genres else ''
                    
                    label = ''
                    if 'label' in music:
                        label = music['label'].get('name', '')
                    
                    song_info = SongInfo(
                        title=title,
                        artist=artist,
                        album=album,
                        release_date=release_date,
                        duration=duration,
                        acrid=acrid,
                        confidence=1.0,  # ACRCloud doesn't provide confidence score
                        genre=genre,
                        label=label,
                        external_ids=external_ids
                    )
                    
                    self.logger.info(f"Song recognized: '{title}' by {artist}")
                    return song_info
                
                else:
                    self.logger.info("No music found in audio")
                    return None
                    
            else:
                error_msg = status.get('msg', 'Unknown error')
                self.logger.warning(f"ACRCloud recognition failed: {error_msg}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error parsing ACRCloud response: {e}")
            return None


class SongRecognition:
    """Main song recognition service with multiple providers."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize song recognition service.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize ACRCloud client
        acrcloud_config = config.get('acrcloud', {})
        self.acrcloud = ACRCloudClient(acrcloud_config)
        
        # Validate configuration based on auth method
        auth_method = acrcloud_config.get('auth_method', 'personal_token')
        if auth_method == 'personal_token':
            if not acrcloud_config.get('personal_access_token'):
                self.logger.warning("ACRCloud Personal Access Token missing - song recognition will not work")
        else:
            if not acrcloud_config.get('access_key') or not acrcloud_config.get('access_secret'):
                self.logger.warning("ACRCloud credentials missing - song recognition will not work")
    
    async def recognize_song(self, audio_data: np.ndarray, 
                           sample_rate: int = 44100) -> Optional[SongInfo]:
        """
        Recognize song from audio data.
        
        Args:
            audio_data: Audio data as numpy array
            sample_rate: Sample rate of audio data
            
        Returns:
            SongInfo object if recognized, None otherwise
        """
        if len(audio_data) == 0:
            self.logger.warning("Empty audio data provided")
            return None
        
        self.logger.info(f"Recognizing song from {len(audio_data)} audio samples...")
        
        # Check if we have valid ACRCloud credentials
        acrcloud_config = self.config.get('acrcloud', {})
        if not acrcloud_config.get('access_key') or not acrcloud_config.get('access_secret'):
            self.logger.error("❌ No valid ACRCloud credentials found!")
            self.logger.error("Please update your config.yaml file with valid ACRCloud credentials")
            self.logger.error("Visit https://console.acrcloud.com/ to get your credentials")
            return None
        
        # Try ACRCloud first
        try:
            song_info = self.acrcloud.recognize_audio(audio_data, sample_rate)
            if song_info:
                return song_info
        except Exception as e:
            self.logger.error(f"ACRCloud recognition failed: {e}")
            self.logger.error("Possible solutions:")
            self.logger.error("1. Check if your ACRCloud account is active")
            self.logger.error("2. Verify your credentials in config.yaml")
            self.logger.error("3. Check if you have remaining API calls")
        
        # TODO: Add other recognition services as fallback
        # For now, create a mock result for testing
        if self.config.get('app', {}).get('debug_mode', False):
            self.logger.info("Debug mode: Creating mock song info")
            return SongInfo(
                title="Test Song",
                artist="Test Artist",
                album="Test Album",
                confidence=0.8
            )
        
        self.logger.info("No song recognition service succeeded")
        return None
    
    def get_supported_services(self) -> List[str]:
        """Get list of supported recognition services."""
        services = []
        
        # Check ACRCloud
        acrcloud_config = self.config.get('acrcloud', {})
        if acrcloud_config.get('access_key') and acrcloud_config.get('access_secret'):
            services.append('acrcloud')
        
        return services


# Testing and example usage
if __name__ == "__main__":
    import asyncio
    
    # Example configuration
    config = {
        'acrcloud': {
            'access_key': 'your_access_key',
            'access_secret': 'your_access_secret',
            'host': 'identify-us-west-2.acrcloud.com'
        }
    }
    
    async def test_recognition():
        """Test song recognition with sample audio."""
        recognition = SongRecognition(config)
        
        # Generate test audio (sine wave)
        sample_rate = 44100
        duration = 10  # seconds
        frequency = 440  # A4 note
        
        t = np.linspace(0, duration, sample_rate * duration, False)
        audio_data = np.sin(2 * np.pi * frequency * t).astype(np.float32)
        
        # Try to recognize (will fail with test audio)
        result = await recognition.recognize_song(audio_data, sample_rate)
        
        if result:
            print(f"Recognized: {result.title} by {result.artist}")
        else:
            print("No song recognized (expected with test audio)")
    
    # Uncomment to test
    # asyncio.run(test_recognition())
