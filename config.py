"""
Configuration module for Fyers Trading Dashboard
Loads configuration from environment variables
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

class Config:
    """Configuration class for the application"""
    
    # Fyers API Configuration
    FYERS_CLIENT_ID = os.getenv('FYERS_CLIENT_ID', 'DD4VBOCE5K')
    FYERS_SECRET_KEY = os.getenv('FYERS_SECRET_KEY', 'your_secret_key_here')
    FYERS_REDIRECT_URI = os.getenv('FYERS_REDIRECT_URI', 'http://127.0.0.1:3000/auth/callback')
    
    # Flask Configuration
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    PORT = int(os.getenv('FLASK_PORT', 3000))
    HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    
    # Session Configuration
    SESSION_PERMANENT = os.getenv('SESSION_PERMANENT', 'False').lower() == 'true'
    SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'False').lower() == 'true'
    SESSION_COOKIE_HTTPONLY = os.getenv('SESSION_COOKIE_HTTPONLY', 'True').lower() == 'true'
    
    # Cache Configuration
    CACHE_DURATION_HOURS = int(os.getenv('CACHE_DURATION_HOURS', 1))
    CACHE_FILE = os.getenv('CACHE_FILE', 'fyers_symbols_cache.json')
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'DEBUG')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/fyers_trading.log')
    
    # Database Configuration (for future use)
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///fyers_trading.db')
    
    # Email Configuration (for notifications - future use)
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    EMAIL_USERNAME = os.getenv('EMAIL_USERNAME', '')
    EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
    
    @classmethod
    def validate_config(cls):
        """Validate that required configuration is present"""
        required_vars = [
            ('FYERS_CLIENT_ID', cls.FYERS_CLIENT_ID),
            ('FYERS_SECRET_KEY', cls.FYERS_SECRET_KEY),
        ]
        
        missing_vars = []
        for var_name, var_value in required_vars:
            if not var_value or var_value in ['your_client_id_here', 'your_secret_key_here']:
                missing_vars.append(var_name)
        
        if missing_vars:
            print(f"⚠️  WARNING: Missing required configuration:")
            for var in missing_vars:
                print(f"   - {var}")
            print(f"   Please copy 'config_example.env' to '.env' and fill in your values.")
            return False
        
        return True
    
    @classmethod
    def print_config_status(cls):
        """Print current configuration status"""
        print("🔧 Configuration Status:")
        print(f"   Client ID: {'✅ Set' if cls.FYERS_CLIENT_ID and cls.FYERS_CLIENT_ID != 'your_client_id_here' else '❌ Missing'}")
        print(f"   Secret Key: {'✅ Set' if cls.FYERS_SECRET_KEY and cls.FYERS_SECRET_KEY != 'your_secret_key_here' else '❌ Missing'}")
        print(f"   Redirect URI: {cls.FYERS_REDIRECT_URI}")
        print(f"   Debug Mode: {'✅ Enabled' if cls.DEBUG else '❌ Disabled'}")
        print(f"   Port: {cls.PORT}")
        
    @classmethod
    def get_fyers_config(cls):
        """Get Fyers API configuration as a dictionary"""
        return {
            'client_id': cls.FYERS_CLIENT_ID,
            'secret_key': cls.FYERS_SECRET_KEY,
            'redirect_uri': cls.FYERS_REDIRECT_URI
        }

# Create a default config instance
config = Config()

# Validate configuration on import
if __name__ == "__main__":
    config.print_config_status()
    config.validate_config()
