import os
import json
from typing import Any, Dict

class Config:
    """Configuration settings for the Flask application."""
    
    def __init__(self):
        self.load_config()

    def load_config(self) -> None:
        """Load configuration from environment variables or defaults."""
        self.SECRET_KEY = os.getenv('SECRET_KEY', 'your_default_secret_key')
        self.DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///default.db')
        self.DEBUG = os.getenv('DEBUG', 'False').lower() in ('true', '1', 't')
        self.LOGGING_LEVEL = os.getenv('LOGGING_LEVEL', 'INFO').upper()
        self.ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost').split(',')

        self.validate_config()

    def validate_config(self) -> None:
        """Validate configuration settings."""
        if not self.SECRET_KEY:
            raise ValueError("SECRET_KEY must be set.")
        if not self.DATABASE_URI:
            raise ValueError("DATABASE_URI must be set.")

    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as a dictionary."""
        return {
            'SECRET_KEY': self.SECRET_KEY,
            'DATABASE_URI': self.DATABASE_URI,
            'DEBUG': self.DEBUG,
            'LOGGING_LEVEL': self.LOGGING_LEVEL,
            'ALLOWED_HOSTS': self.ALLOWED_HOSTS,
        }

def save_config_to_file(config: Config, filename: str = 'config.json') -> None:
    """Save configuration settings to a JSON file."""
    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w') as config_file:
            json.dump(config.to_dict(), config_file, indent=4)
    except Exception as e:
        raise RuntimeError(f"Failed to save configuration to {filename}: {e}")

def load_config_from_file(filename: str = 'config.json') -> Config:
    """Load configuration settings from a JSON file."""
    try:
        with open(filename, 'r') as config_file:
            config_data = json.load(config_file)
            config = Config()
            config.SECRET_KEY = config_data.get('SECRET_KEY', config.SECRET_KEY)
            config.DATABASE_URI = config_data.get('DATABASE_URI', config.DATABASE_URI)
            config.DEBUG = config_data.get('DEBUG', config.DEBUG)
            config.LOGGING_LEVEL = config_data.get('LOGGING_LEVEL', config.LOGGING_LEVEL)
            config.ALLOWED_HOSTS = config_data.get('ALLOWED_HOSTS', config.ALLOWED_HOSTS)
            return config
    except FileNotFoundError:
        raise FileNotFoundError(f"Configuration file {filename} not found.")
    except json.JSONDecodeError:
        raise ValueError(f"Configuration file {filename} is not valid JSON.")
    except Exception as e:
        raise RuntimeError(f"Failed to load configuration from {filename}: {e}")

config = Config()  # Initialize the configuration
save_config_to_file(config)  # Save the initial configuration to a file