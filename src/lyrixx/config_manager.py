"""
Configuration management for Lyrixx.

Handles loading and managing configuration settings from YAML files,
environment variables, and user preferences.
"""

import os
import yaml
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from dotenv import load_dotenv


@dataclass
class ACRCloudConfig:
    """ACRCloud configuration settings."""
    # New Personal Access Token method
    personal_access_token: str = ""
    
    # Legacy access key method (deprecated)
    access_key: str = ""
    access_secret: str = ""
    
    host: str = "identify-us-west-2.acrcloud.com"
    timeout: int = 10
    auth_method: str = "personal_token"  # "personal_token" or "legacy"


@dataclass
class ApiaryConfig:
    """Apiary configuration settings."""
    api_key: str = ""
    base_url: str = "https://polls.apiblueprint.org/"


@dataclass
class GeniusConfig:
    """Genius configuration settings."""
    access_token: str = ""
    base_url: str = "https://api.genius.com/"


@dataclass
class TranslationConfig:
    """Translation service configuration."""
    service: str = "google"  # or "deepl"
    google_api_key: str = ""
    deepl_api_key: str = ""


@dataclass
class AudioConfig:
    """Audio processing configuration."""
    sample_rate: int = 44100
    chunk_size: int = 1024
    record_duration: int = 10
    input_device: Optional[int] = None


@dataclass
class UIConfig:
    """UI appearance configuration."""
    theme: str = "dark"
    font_family: str = "Arial"
    font_size: int = 12
    highlight_color: str = "#FFD700"
    background_color: str = "#2B2B2B"
    text_color: str = "#FFFFFF"


@dataclass
class AppConfig:
    """General application configuration."""
    default_language: str = "en"
    auto_detect: bool = True
    cache_lyrics: bool = True
    cache_duration: int = 7  # days
    log_level: str = "INFO"


@dataclass
class LyrixxConfig:
    """Main Lyrixx configuration container."""
    acrcloud: ACRCloudConfig = field(default_factory=ACRCloudConfig)
    apiary: ApiaryConfig = field(default_factory=ApiaryConfig)
    genius: GeniusConfig = field(default_factory=GeniusConfig)
    translation: TranslationConfig = field(default_factory=TranslationConfig)
    audio: AudioConfig = field(default_factory=AudioConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    app: AppConfig = field(default_factory=AppConfig)


class ConfigManager:
    """Manages configuration loading and validation for Lyrixx."""
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_dir: Directory containing configuration files
        """
        if config_dir is None:
            # Default to config directory relative to this file
            self.config_dir = Path(__file__).parent.parent.parent / "config"
        else:
            self.config_dir = Path(config_dir)
            
        self.config_file = self.config_dir / "config.yaml"
        self.example_config_file = self.config_dir / "config.example.yaml"
        
        self.logger = logging.getLogger(__name__)
        self._config: Optional[LyrixxConfig] = None
        
        # Load environment variables
        load_dotenv()
    
    def load_config(self) -> LyrixxConfig:
        """
        Load configuration from files and environment variables.
        
        Returns:
            LyrixxConfig object with all settings
            
        Raises:
            FileNotFoundError: If no configuration file is found
            yaml.YAMLError: If configuration file is invalid
        """
        if self._config is not None:
            return self._config
            
        config_data = {}
        
        # Try to load main config file
        if self.config_file.exists():
            self.logger.info(f"Loading config from {self.config_file}")
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f) or {}
        elif self.example_config_file.exists():
            self.logger.warning(f"Main config not found, loading example from {self.example_config_file}")
            with open(self.example_config_file, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f) or {}
        else:
            self.logger.warning("No configuration file found, using defaults")
        
        # Override with environment variables
        config_data = self._apply_env_overrides(config_data)
        
        # Create config object
        self._config = self._create_config_object(config_data)
        
        # Validate configuration
        self._validate_config(self._config)
        
        return self._config
    
    def _apply_env_overrides(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply environment variable overrides to configuration."""
        env_mappings = {
            'LYRIXX_ACRCLOUD_ACCESS_KEY': ['acrcloud', 'access_key'],
            'LYRIXX_ACRCLOUD_ACCESS_SECRET': ['acrcloud', 'access_secret'],
            'LYRIXX_APIARY_API_KEY': ['apiary', 'api_key'],
            'LYRIXX_GENIUS_ACCESS_TOKEN': ['genius', 'access_token'],
            'LYRIXX_GOOGLE_TRANSLATE_API_KEY': ['translation', 'google_api_key'],
            'LYRIXX_DEEPL_API_KEY': ['translation', 'deepl_api_key'],
        }
        
        for env_var, config_path in env_mappings.items():
            value = os.getenv(env_var)
            if value:
                # Navigate to the nested dictionary location
                current = config_data
                for key in config_path[:-1]:
                    if key not in current:
                        current[key] = {}
                    current = current[key]
                current[config_path[-1]] = value
                self.logger.info(f"Override from {env_var}")
        
        return config_data
    
    def _create_config_object(self, config_data: Dict[str, Any]) -> LyrixxConfig:
        """Create LyrixxConfig object from dictionary data."""
        config = LyrixxConfig()
        
        # ACRCloud config
        if 'acrcloud' in config_data:
            acrcloud_data = config_data['acrcloud']
            config.acrcloud = ACRCloudConfig(
                personal_access_token=acrcloud_data.get('personal_access_token', ''),
                access_key=acrcloud_data.get('access_key', ''),
                access_secret=acrcloud_data.get('access_secret', ''),
                host=acrcloud_data.get('host', 'identify-us-west-2.acrcloud.com'),
                timeout=acrcloud_data.get('timeout', 10),
                auth_method=acrcloud_data.get('auth_method', 'personal_token')
            )
        
        # Apiary config
        if 'apiary' in config_data:
            apiary_data = config_data['apiary']
            config.apiary = ApiaryConfig(
                api_key=apiary_data.get('api_key', ''),
                base_url=apiary_data.get('base_url', 'https://polls.apiblueprint.org/')
            )
        
        # Genius config
        if 'genius' in config_data:
            genius_data = config_data['genius']
            config.genius = GeniusConfig(
                access_token=genius_data.get('access_token', ''),
                base_url=genius_data.get('base_url', 'https://api.genius.com/')
            )
        
        # Translation config
        if 'translation' in config_data:
            trans_data = config_data['translation']
            config.translation = TranslationConfig(
                service=trans_data.get('service', 'google'),
                google_api_key=trans_data.get('google_api_key', ''),
                deepl_api_key=trans_data.get('deepl_api_key', '')
            )
        
        # Audio config
        if 'audio' in config_data:
            audio_data = config_data['audio']
            config.audio = AudioConfig(
                sample_rate=audio_data.get('sample_rate', 44100),
                chunk_size=audio_data.get('chunk_size', 1024),
                record_duration=audio_data.get('record_duration', 10),
                input_device=audio_data.get('input_device')
            )
        
        # UI config
        if 'ui' in config_data:
            ui_data = config_data['ui']
            config.ui = UIConfig(
                theme=ui_data.get('theme', 'dark'),
                font_family=ui_data.get('font_family', 'Arial'),
                font_size=ui_data.get('font_size', 12),
                highlight_color=ui_data.get('highlight_color', '#FFD700'),
                background_color=ui_data.get('background_color', '#2B2B2B'),
                text_color=ui_data.get('text_color', '#FFFFFF')
            )
        
        # App config
        if 'app' in config_data:
            app_data = config_data['app']
            config.app = AppConfig(
                default_language=app_data.get('default_language', 'en'),
                auto_detect=app_data.get('auto_detect', True),
                cache_lyrics=app_data.get('cache_lyrics', True),
                cache_duration=app_data.get('cache_duration', 7),
                log_level=app_data.get('log_level', 'INFO')
            )
        
        return config
    
    def _validate_config(self, config: LyrixxConfig) -> None:
        """Validate configuration and warn about missing required settings."""
        warnings = []
        
        # Check ACRCloud credentials based on auth method
        if config.acrcloud.auth_method == "personal_token":
            if not config.acrcloud.personal_access_token:
                warnings.append("ACRCloud Personal Access Token missing - song recognition will not work")
        else:  # legacy method
            if not config.acrcloud.access_key or not config.acrcloud.access_secret:
                warnings.append("ACRCloud legacy credentials missing - song recognition will not work")
            
        if not config.apiary.api_key:
            warnings.append("Apiary API key missing - lyrics fetching will not work")
            
        if not config.genius.access_token:
            warnings.append("Genius access token missing - fallback lyrics will not work")
        
        for warning in warnings:
            self.logger.warning(warning)
    
    def get_config(self) -> LyrixxConfig:
        """Get current configuration, loading if necessary."""
        if self._config is None:
            return self.load_config()
        return self._config
    
    def reload_config(self) -> LyrixxConfig:
        """Force reload configuration from files."""
        self._config = None
        return self.load_config()


# Global config manager instance
_config_manager: Optional[ConfigManager] = None


def get_config_manager() -> ConfigManager:
    """Get global configuration manager instance."""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def get_config() -> LyrixxConfig:
    """Get current configuration."""
    return get_config_manager().get_config()
