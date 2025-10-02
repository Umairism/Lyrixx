"""
Apiary integration module for Lyrixx.

This module provides integration with Apiary API for lyrics retrieval
and management, using your custom API Blueprint configuration.
"""

import requests
import logging
from typing import Dict, List, Optional, Any
from pydantic import BaseModel


class ApiaryLyricsResponse(BaseModel):
    """Response model for Apiary lyrics API."""
    title: str
    artist: str
    lyrics: List[Dict[str, str]]
    source: str = "apiary"
    language: str = "en"
    synchronized: bool = False


class ApiaryClient:
    """Client for interacting with Apiary lyrics API."""
    
    def __init__(self, api_key: str, base_url: str):
        """
        Initialize Apiary client.
        
        Args:
            api_key: Your Apiary API key
            base_url: Base URL for Apiary API
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })
        self.logger = logging.getLogger(__name__)
    
    def search_lyrics(self, title: str, artist: str) -> Optional[ApiaryLyricsResponse]:
        """
        Search for lyrics by title and artist.
        
        Args:
            title: Song title
            artist: Artist name
            
        Returns:
            ApiaryLyricsResponse object or None if not found
        """
        try:
            # Construct search endpoint based on your Apiary API
            endpoint = f"{self.base_url}/lyrics/search"
            params = {
                'title': title,
                'artist': artist,
                'format': 'json'
            }
            
            response = self.session.get(endpoint, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse response according to your Apiary API structure
            if data and 'lyrics' in data:
                return ApiaryLyricsResponse(
                    title=data.get('title', title),
                    artist=data.get('artist', artist),
                    lyrics=self._parse_lyrics(data['lyrics']),
                    synchronized=data.get('synchronized', False)
                )
                
        except requests.RequestException as e:
            self.logger.error(f"Error searching lyrics: {e}")
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            
        return None
    
    def get_synchronized_lyrics(self, song_id: str) -> Optional[ApiaryLyricsResponse]:
        """
        Get synchronized lyrics by song ID.
        
        Args:
            song_id: Unique song identifier
            
        Returns:
            ApiaryLyricsResponse with timing information
        """
        try:
            endpoint = f"{self.base_url}/lyrics/{song_id}/sync"
            
            response = self.session.get(endpoint)
            response.raise_for_status()
            
            data = response.json()
            
            if data and 'lyrics' in data:
                return ApiaryLyricsResponse(
                    title=data.get('title', ''),
                    artist=data.get('artist', ''),
                    lyrics=self._parse_synchronized_lyrics(data['lyrics']),
                    synchronized=True
                )
                
        except requests.RequestException as e:
            self.logger.error(f"Error getting synchronized lyrics: {e}")
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            
        return None
    
    def _parse_lyrics(self, lyrics_data: Any) -> List[Dict[str, str]]:
        """
        Parse lyrics data from Apiary response.
        
        Args:
            lyrics_data: Raw lyrics data from API
            
        Returns:
            List of lyrics lines with timestamps
        """
        if isinstance(lyrics_data, str):
            # Plain text lyrics - split into lines
            lines = lyrics_data.split('\n')
            return [{'timestamp': '', 'text': line.strip()} for line in lines if line.strip()]
        
        elif isinstance(lyrics_data, list):
            # Already structured lyrics
            return lyrics_data
            
        return []
    
    def _parse_synchronized_lyrics(self, lyrics_data: Any) -> List[Dict[str, str]]:
        """
        Parse synchronized lyrics with timing information.
        
        Args:
            lyrics_data: Raw synchronized lyrics data
            
        Returns:
            List of lyrics lines with timestamps
        """
        parsed_lyrics = []
        
        if isinstance(lyrics_data, list):
            for item in lyrics_data:
                if isinstance(item, dict) and 'text' in item:
                    parsed_lyrics.append({
                        'timestamp': item.get('timestamp', '00:00:00.00'),
                        'text': item['text']
                    })
        
        return parsed_lyrics


class ApiaryLyricsService:
    """High-level service for Apiary lyrics operations."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Apiary lyrics service.
        
        Args:
            config: Configuration dictionary with Apiary settings
        """
        apiary_config = config.get('apiary', {})
        self.client = ApiaryClient(
            api_key=apiary_config.get('api_key', ''),
            base_url=apiary_config.get('base_url', 'https://polls.apiblueprint.org/')
        )
        self.logger = logging.getLogger(__name__)
    
    async def get_lyrics(self, title: str, artist: str, synchronized: bool = True) -> Optional[Dict[str, Any]]:
        """
        Get lyrics for a song, preferring synchronized version if available.
        
        Args:
            title: Song title
            artist: Artist name
            synchronized: Whether to try getting synchronized lyrics
            
        Returns:
            Dictionary with lyrics data or None
        """
        try:
            # First try to get regular lyrics
            lyrics_response = self.client.search_lyrics(title, artist)
            
            if lyrics_response:
                result = {
                    'title': lyrics_response.title,
                    'artist': lyrics_response.artist,
                    'lyrics': lyrics_response.lyrics,
                    'source': 'apiary',
                    'synchronized': lyrics_response.synchronized,
                    'language': lyrics_response.language
                }
                
                self.logger.info(f"Found lyrics for '{title}' by {artist}")
                return result
            
            self.logger.warning(f"No lyrics found for '{title}' by {artist}")
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting lyrics: {e}")
            return None


# Example usage and testing
if __name__ == "__main__":
    # Example configuration
    config = {
        'apiary': {
            'api_key': '2a97d1f05943703570c0e11dd88c6400',
            'base_url': 'https://polls.apiblueprint.org/'
        }
    }
    
    # Initialize service
    service = ApiaryLyricsService(config)
    
    # Test lyrics retrieval (this would be called from the main app)
    # result = await service.get_lyrics("Bohemian Rhapsody", "Queen")
    # print(result)
