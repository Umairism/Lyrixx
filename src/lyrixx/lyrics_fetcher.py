"""
Lyrics fetcher module for Lyrixx.

Connects to Apiary and Genius APIs to retrieve lyrics in LRC format
if available, and handles API responses with fallback support.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Union
from .apiary_client import ApiaryLyricsService
from .config_manager import ConfigManager


class LyricsFetcher:
    """
    Main lyrics fetcher that handles multiple sources with priority and fallback.
    Primary: Apiary API
    Fallback: Genius API
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize lyrics fetcher with configuration.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize primary service (Apiary)
        self.apiary_service = ApiaryLyricsService(config)
        
        # TODO: Initialize fallback services
        # self.genius_service = GeniusLyricsService(config)
        
    async def fetch_lyrics(
        self, 
        title: str, 
        artist: str, 
        album: Optional[str] = None,
        synchronized: bool = True
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch lyrics with fallback support.
        
        Args:
            title: Song title
            artist: Artist name
            album: Album name (optional)
            synchronized: Whether to prefer synchronized lyrics
            
        Returns:
            Dictionary with lyrics data or None
        """
        self.logger.info(f"Fetching lyrics for '{title}' by {artist}")
        
        # Try Apiary first
        try:
            lyrics = await self.apiary_service.get_lyrics(title, artist, synchronized)
            if lyrics:
                self.logger.info("Lyrics found via Apiary")
                return lyrics
        except Exception as e:
            self.logger.warning(f"Apiary service failed: {e}")
        
        # TODO: Add Genius fallback
        # try:
        #     lyrics = await self.genius_service.get_lyrics(title, artist)
        #     if lyrics:
        #         self.logger.info("Lyrics found via Genius (fallback)")
        #         return lyrics
        # except Exception as e:
        #     self.logger.warning(f"Genius service failed: {e}")
        
        self.logger.error(f"No lyrics found for '{title}' by {artist}")
        return None
    
    async def search_songs(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for songs by query string.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of song matches
        """
        # TODO: Implement search functionality
        self.logger.info(f"Searching for songs: {query}")
        return []


# TODO: Implement this when we have the main config system ready
if __name__ == "__main__":
    # Example usage
    config = {
        'apiary': {
            'api_key': '2a97d1f05943703570c0e11dd88c6400',
            'base_url': 'https://polls.apiblueprint.org/'
        }
    }
    
    async def test_fetcher():
        fetcher = LyricsFetcher(config)
        result = await fetcher.fetch_lyrics("Bohemian Rhapsody", "Queen")
        print(result)
    
    # asyncio.run(test_fetcher())
