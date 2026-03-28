"""
Application Configuration Module.

Handles all configuration settings for the messenger application.
Uses environment variables with sensible defaults.
"""

import os
from dataclasses import dataclass
from typing import Optional
from pathlib import Path

# Load environment variables from .env file if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


@dataclass
class DatabaseConfig:
    """Database connection configuration."""
    host: str = "localhost"
    port: int = 5432
    name: str = "messenger_db"
    user: str = "postgres"
    password: str = ""

    @property
    def connection_string(self) -> str:
        """Generate PostgreSQL connection string."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"

    @property
    def async_connection_string(self) -> str:
        """Generate async PostgreSQL connection string."""
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


@dataclass
class AuthConfig:
    """Authentication configuration."""
    secret_key: str = "change-this-in-production-use-openssl-rand-hex-32"
    token_expiry_hours: int = 24
    password_min_length: int = 8
    special_id_prefix: str = "*"
    special_id_length: int = 5  # Results in *12345 format (prefix + 5 digits)


@dataclass
class AppConfig:
    """Main application configuration."""
    name: str = "Messenger App"
    version: str = "0.1.0"
    debug: bool = False
    
    # Paths
    base_dir: Path = Path(__file__).parent.parent
    assets_dir: Path = base_dir / "assets"
    uploads_dir: Path = base_dir / "uploads"
    
    # Database
    database: DatabaseConfig = None
    
    # Auth
    auth: AuthConfig = None
    
    def __post_init__(self):
        """Initialize nested configs."""
        if self.database is None:
            self.database = DatabaseConfig(
                host=os.getenv("DB_HOST", "localhost"),
                port=int(os.getenv("DB_PORT", 5432)),
                name=os.getenv("DB_NAME", "messenger_db"),
                user=os.getenv("DB_USER", "postgres"),
                password=os.getenv("DB_PASSWORD", ""),
            )
        if self.auth is None:
            self.auth = AuthConfig(
                secret_key=os.getenv("SECRET_KEY", self.auth.secret_key if hasattr(self, 'auth') and self.auth else "dev-secret-key-change-in-prod"),
                token_expiry_hours=int(os.getenv("TOKEN_EXPIRY_HOURS", 24)),
            )
        
        # Ensure directories exist
        self.uploads_dir.mkdir(parents=True, exist_ok=True)


# Global config instance
config = AppConfig()


def get_config() -> AppConfig:
    """Get the global configuration instance."""
    return config


def reload_config() -> AppConfig:
    """Reload configuration from environment."""
    global config
    config = AppConfig()
    return config
