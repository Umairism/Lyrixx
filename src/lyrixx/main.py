"""
Main application entry point for Lyrixx.

This module serves as the orchestrator for all other modules and provides
the main application window and workflow coordination.
"""

import asyncio
import logging
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path
from typing import Optional, Dict, Any

from .config_manager import get_config, get_config_manager, LyrixxConfig
from .lyrics_fetcher import LyricsFetcher
from .audio_input import AudioInput
from .song_recognition import SongRecognition


class LyrixxApp:
    """Main Lyrixx application class."""
    
    def __init__(self):
        """Initialize the Lyrixx application."""
        self.config: Optional[LyrixxConfig] = None
        self.root: Optional[tk.Tk] = None
        self.lyrics_fetcher: Optional[LyricsFetcher] = None
        self.audio_input: Optional[AudioInput] = None
        self.song_recognition: Optional[SongRecognition] = None
        
        # UI components
        self.status_label: Optional[tk.Label] = None
        self.lyrics_text: Optional[scrolledtext.ScrolledText] = None
        self.search_entry: Optional[tk.Entry] = None
        self.artist_entry: Optional[tk.Entry] = None
        
        # Current song info and detection state
        self.current_song: Dict[str, str] = {}
        self.is_detecting = False
        self.detection_thread: Optional[threading.Thread] = None
        
        self.setup_logging()
        self.logger = logging.getLogger(__name__)
        
    def setup_logging(self):
        """Set up logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('lyrixx.log')
            ]
        )
    
    def load_configuration(self) -> bool:
        """
        Load application configuration.
        
        Returns:
            True if configuration loaded successfully, False otherwise
        """
        try:
            self.config = get_config()
            
            # Set logging level from config
            log_level = getattr(logging, self.config.app.log_level.upper(), logging.INFO)
            logging.getLogger().setLevel(log_level)
            
            self.logger.info("Configuration loaded successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load configuration: {e}")
            messagebox.showerror("Configuration Error", 
                               f"Failed to load configuration:\n{e}\n\n"
                               "Please check your config.yaml file.")
            return False
    
    def initialize_services(self):
        """Initialize all application services."""
        if not self.config:
            raise RuntimeError("Configuration not loaded")
            
        try:
            # Initialize all services
            config_dict = self._config_to_dict(self.config)
            self.lyrics_fetcher = LyricsFetcher(config_dict)
            self.audio_input = AudioInput(config_dict)
            self.song_recognition = SongRecognition(config_dict)
            
            # TODO: Initialize translation service
            # self.translation = Translation(config_dict)
            
            self.logger.info("Services initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize services: {e}")
            raise
    
    def _config_to_dict(self, config: LyrixxConfig) -> Dict[str, Any]:
        """Convert LyrixxConfig to dictionary for service initialization."""
        return {
            'acrcloud': {
                'personal_access_token': config.acrcloud.personal_access_token,
                'access_key': config.acrcloud.access_key,
                'access_secret': config.acrcloud.access_secret,
                'host': config.acrcloud.host,
                'timeout': config.acrcloud.timeout,
                'auth_method': config.acrcloud.auth_method
            },
            'apiary': {
                'api_key': config.apiary.api_key,
                'base_url': config.apiary.base_url
            },
            'genius': {
                'access_token': config.genius.access_token,
                'base_url': config.genius.base_url
            },
            'translation': {
                'service': config.translation.service,
                'google_api_key': config.translation.google_api_key,
                'deepl_api_key': config.translation.deepl_api_key
            },
            'audio': {
                'sample_rate': config.audio.sample_rate,
                'chunk_size': config.audio.chunk_size,
                'record_duration': config.audio.record_duration,
                'input_device': config.audio.input_device
            },
            'ui': {
                'theme': config.ui.theme,
                'font_family': config.ui.font_family,
                'font_size': config.ui.font_size,
                'highlight_color': config.ui.highlight_color,
                'background_color': config.ui.background_color,
                'text_color': config.ui.text_color
            },
            'app': {
                'default_language': config.app.default_language,
                'auto_detect': config.app.auto_detect,
                'cache_lyrics': config.app.cache_lyrics,
                'cache_duration': config.app.cache_duration,
                'log_level': config.app.log_level
            }
        }
    
    def setup_ui(self):
        """Set up the main user interface."""
        self.root = tk.Tk()
        self.root.title("🎵 Lyrixx - Real-time Lyrics Synchronization")
        self.root.geometry("800x600")
        
        # Apply theme
        if self.config:
            self.root.configure(bg=self.config.ui.background_color)
        
        self.create_menu()
        self.create_main_layout()
        
        # Center window on screen
        self.center_window()
        
        self.logger.info("UI setup completed")
    
    def create_menu(self):
        """Create the application menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Settings", command=self.show_settings)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_closing)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Start Audio Detection", command=self.start_audio_detection)
        tools_menu.add_command(label="Stop Audio Detection", command=self.stop_audio_detection)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_main_layout(self):
        """Create the main application layout."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Search section
        search_frame = ttk.LabelFrame(main_frame, text="Manual Search", padding="10")
        search_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        search_frame.columnconfigure(1, weight=1)
        
        ttk.Label(search_frame, text="Song:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.search_entry = ttk.Entry(search_frame)
        self.search_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Label(search_frame, text="Artist:").grid(row=0, column=2, sticky=tk.W, padx=(10, 5))
        self.artist_entry = ttk.Entry(search_frame)
        self.artist_entry.grid(row=0, column=3, sticky=(tk.W, tk.E), padx=(0, 5))
        
        search_btn = ttk.Button(search_frame, text="Search Lyrics", command=self.search_lyrics)
        search_btn.grid(row=0, column=4, padx=(10, 0))
        
        # Status section
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.status_label = ttk.Label(status_frame, text="Ready - Start audio detection or search manually")
        self.status_label.grid(row=0, column=0, sticky=tk.W)
        
        # Lyrics display section
        lyrics_frame = ttk.LabelFrame(main_frame, text="Lyrics", padding="10")
        lyrics_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        lyrics_frame.columnconfigure(0, weight=1)
        lyrics_frame.rowconfigure(0, weight=1)
        
        self.lyrics_text = scrolledtext.ScrolledText(
            lyrics_frame,
            wrap=tk.WORD,
            width=80,
            height=20,
            font=(self.config.ui.font_family if self.config else "Arial", 
                  self.config.ui.font_size if self.config else 12)
        )
        self.lyrics_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        if self.config:
            self.lyrics_text.configure(
                bg=self.config.ui.background_color,
                fg=self.config.ui.text_color,
                insertbackground=self.config.ui.text_color
            )
    
    def center_window(self):
        """Center the window on the screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def search_lyrics(self):
        """Search for lyrics manually."""
        song = self.search_entry.get().strip()
        artist = self.artist_entry.get().strip()
        
        if not song or not artist:
            messagebox.showwarning("Input Required", "Please enter both song title and artist name.")
            return
        
        self.status_label.config(text=f"Searching lyrics for '{song}' by {artist}...")
        self.lyrics_text.delete(1.0, tk.END)
        
        # Run async search in separate thread
        threading.Thread(target=self._search_lyrics_async, args=(song, artist), daemon=True).start()
    
    def _search_lyrics_async(self, song: str, artist: str):
        """Async helper for lyrics search."""
        try:
            # Create new event loop for this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                self.lyrics_fetcher.fetch_lyrics(song, artist)
            )
            
            # Update UI in main thread
            self.root.after(0, self._update_lyrics_display, result, song, artist)
            
        except Exception as e:
            self.logger.error(f"Error searching lyrics: {e}")
            self.root.after(0, self._show_lyrics_error, str(e))
    
    def _update_lyrics_display(self, result: Optional[Dict[str, Any]], song: str, artist: str):
        """Update the lyrics display with search results."""
        if result and result.get('lyrics'):
            lyrics_lines = result['lyrics']
            
            # Display lyrics
            self.lyrics_text.delete(1.0, tk.END)
            
            if isinstance(lyrics_lines, list):
                for line in lyrics_lines:
                    if isinstance(line, dict):
                        text = line.get('text', '')
                        timestamp = line.get('timestamp', '')
                        if timestamp:
                            self.lyrics_text.insert(tk.END, f"[{timestamp}] {text}\n")
                        else:
                            self.lyrics_text.insert(tk.END, f"{text}\n")
                    else:
                        self.lyrics_text.insert(tk.END, f"{line}\n")
            else:
                self.lyrics_text.insert(tk.END, str(lyrics_lines))
            
            self.status_label.config(text=f"Lyrics loaded for '{song}' by {artist}")
            
            # Store current song info
            self.current_song = {
                'title': song,
                'artist': artist,
                'source': result.get('source', 'unknown')
            }
            
        else:
            self.lyrics_text.delete(1.0, tk.END)
            self.lyrics_text.insert(tk.END, f"No lyrics found for '{song}' by {artist}")
            self.status_label.config(text="No lyrics found")
    
    def _show_lyrics_error(self, error_msg: str):
        """Show lyrics search error."""
        self.status_label.config(text="Error searching lyrics")
        self.lyrics_text.delete(1.0, tk.END)
        self.lyrics_text.insert(tk.END, f"Error: {error_msg}")
    
    def _detection_loop(self):
        """Main detection loop for continuous song recognition."""
        recognition_interval = 15  # Try to recognize every 15 seconds
        last_recognition = 0
        last_song = None
        
        self.logger.info("Detection loop started")
        
        while self.is_detecting:
            try:
                current_time = time.time()
                
                # Check if it's time to try recognition
                if current_time - last_recognition >= recognition_interval:
                    # Get audio sample for recognition
                    audio_sample = self.audio_input.get_audio_sample(10)  # 10 seconds
                    
                    if audio_sample is not None and len(audio_sample) > 0:
                        # Update status
                        self.root.after(0, lambda: self.status_label.config(text="🔍 Analyzing audio..."))
                        
                        # Create new event loop for this thread
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        
                        # Try to recognize the song
                        song_info = loop.run_until_complete(
                            self.song_recognition.recognize_song(audio_sample)
                        )
                        
                        if song_info:
                            # Check if this is a different song than last time
                            song_key = f"{song_info.title}||{song_info.artist}"
                            
                            if song_key != last_song:
                                last_song = song_key
                                self.logger.info(f"New song detected: {song_info.title} by {song_info.artist}")
                                
                                # Update UI in main thread
                                self.root.after(0, self._handle_song_detected, song_info)
                            else:
                                # Same song, just update status
                                self.root.after(0, lambda: self.status_label.config(
                                    text=f"🎵 Playing: {song_info.title} by {song_info.artist}"
                                ))
                        else:
                            # No song recognized
                            self.root.after(0, lambda: self.status_label.config(text="🎵 Listening... (no song detected)"))
                    
                    last_recognition = current_time
                
                # Sleep briefly before next iteration
                time.sleep(1)
                
            except Exception as e:
                self.logger.error(f"Error in detection loop: {e}")
                self.root.after(0, lambda: self.status_label.config(text="Detection error - continuing..."))
                time.sleep(5)  # Wait a bit before retrying
        
        self.logger.info("Detection loop ended")
    
    def _handle_song_detected(self, song_info):
        """Handle when a new song is detected."""
        try:
            # Update current song info
            self.current_song = {
                'title': song_info.title,
                'artist': song_info.artist,
                'album': song_info.album
            }
            
            # Update search fields
            self.search_entry.delete(0, tk.END)
            self.search_entry.insert(0, song_info.title)
            self.artist_entry.delete(0, tk.END)
            self.artist_entry.insert(0, song_info.artist)
            
            # Update status
            self.status_label.config(text=f"🎵 Detected: {song_info.title} by {song_info.artist} - Fetching lyrics...")
            
            # Auto-fetch lyrics in background
            threading.Thread(
                target=self._search_lyrics_async, 
                args=(song_info.title, song_info.artist), 
                daemon=True
            ).start()
            
        except Exception as e:
            self.logger.error(f"Error handling detected song: {e}")
            self.status_label.config(text="Error processing detected song")
    
    def start_audio_detection(self):
        """Start audio detection mode."""
        if self.is_detecting:
            messagebox.showinfo("Already Running", "Audio detection is already running!")
            return
            
        try:
            self.is_detecting = True
            self.status_label.config(text="Starting audio detection...")
            
            # Start audio input
            self.audio_input.start_recording()
            
            # Start detection loop in separate thread
            self.detection_thread = threading.Thread(target=self._detection_loop, daemon=True)
            self.detection_thread.start()
            
            self.status_label.config(text="🎵 Listening for music... (detecting from system audio)")
            self.logger.info("Audio detection started")
            
        except Exception as e:
            self.is_detecting = False
            self.logger.error(f"Error starting audio detection: {e}")
            self.status_label.config(text="Error starting audio detection")
            messagebox.showerror("Error", f"Could not start audio detection:\n{e}\n\nMake sure you have a microphone or system audio (Stereo Mix) enabled.")
    
    def stop_audio_detection(self):
        """Stop audio detection mode."""
        if not self.is_detecting:
            return
            
        try:
            self.is_detecting = False
            
            # Stop audio input
            if self.audio_input:
                self.audio_input.stop_recording()
            
            # Wait for detection thread to finish
            if self.detection_thread:
                self.detection_thread.join(timeout=2.0)
            
            self.status_label.config(text="Audio detection stopped")
            self.logger.info("Audio detection stopped")
            
        except Exception as e:
            self.logger.error(f"Error stopping audio detection: {e}")
            self.status_label.config(text="Error stopping audio detection")
    
    def show_settings(self):
        """Show settings dialog."""
        # TODO: Implement settings dialog
        messagebox.showinfo("Settings", "Settings dialog will be implemented in a future step!")
    
    def show_about(self):
        """Show about dialog."""
        about_text = """
🎵 Lyrixx v1.0.0

Real-time Lyrics Synchronization App

A Python desktop application that provides 
real-time synchronized lyrics display for songs.

Features:
• Song recognition using ACRCloud
• Lyrics from Apiary API
• Multi-language support
• Karaoke-style highlighting

© 2025 Lyrixx Development Team
        """
        messagebox.showinfo("About Lyrixx", about_text)
    
    def cleanup(self):
        """Clean up resources before closing."""
        try:
            # Stop audio detection
            self.stop_audio_detection()
            
            # Clean up audio input
            if self.audio_input:
                self.audio_input.cleanup()
                
            self.logger.info("Application cleanup completed")
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
    
    def run(self):
        """Run the main application."""
        try:
            self.logger.info("Starting Lyrixx application...")
            
            # Load configuration
            if not self.load_configuration():
                return 1
            
            # Initialize services
            self.initialize_services()
            
            # Set up UI
            self.setup_ui()
            
            # Set cleanup on window close
            self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
            
            # Start main loop
            self.logger.info("Lyrixx application started successfully")
            self.root.mainloop()
            
            return 0
            
        except KeyboardInterrupt:
            self.logger.info("Application interrupted by user")
            self.cleanup()
            return 0
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            messagebox.showerror("Fatal Error", f"A fatal error occurred:\n{e}")
            self.cleanup()
            return 1
    
    def _on_closing(self):
        """Handle application closing."""
        self.cleanup()
        self.root.destroy()


def main():
    """Main entry point for the Lyrixx application."""
    app = LyrixxApp()
    return app.run()


if __name__ == "__main__":
    sys.exit(main())
