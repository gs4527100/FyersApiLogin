#!/usr/bin/env python3
"""
Fyers Trading Dashboard - Startup Script
=========================================

This script helps you get started with the Fyers Trading Dashboard.
It checks dependencies, validates configuration, and starts the application.

Usage:
    python run.py [--port PORT] [--debug] [--help]

Options:
    --port PORT     Port to run the application on (default: 3000)
    --debug         Run in debug mode (default: True in development)
    --help          Show this help message

Before running:
1. Install dependencies: pip install -r requirements.txt
2. Configure your Fyers API credentials in app.py
3. Set up your Fyers app with the correct redirect URI

"""

import os
import sys
import argparse
import subprocess
from pathlib import Path

# Try to import config, but don't fail if not available yet
try:
    from config import config
    CONFIG_AVAILABLE = True
except ImportError:
    CONFIG_AVAILABLE = False
    print("⚠️  Config not found - using default values. Please create .env file.")

def check_dependencies():
    """Check if all required dependencies are installed"""
    print(">> Checking dependencies...")
    
    required_packages = [
        'flask',
        'fyers-apiv3',
        'werkzeug'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"  OK: {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"  MISSING: {package}")
    
    if missing_packages:
        print(f"\nERROR: Missing packages: {', '.join(missing_packages)}")
        print("Please run: pip install -r requirements.txt")
        return False
    
    print("OK: All dependencies are installed!")
    return True

def check_configuration():
    """Check if the application is properly configured"""
    print("\n>> Checking configuration...")
    
    # Check if config.py exists
    if not Path('config.py').exists():
        print("ERROR: config.py not found!")
        return False
    
    # Check if .env file exists
    if not Path('.env').exists():
        print("⚠️  WARNING: .env file not found!")
        print("Please copy 'config_example.env' to '.env' and fill in your values:")
        print("  - FYERS_CLIENT_ID: Your Fyers app ID")
        print("  - FYERS_SECRET_KEY: Your Fyers app secret key")
        print("  - FLASK_SECRET_KEY: Random secret key for Flask sessions")
        print("\nGet your Fyers credentials from: https://myapi.fyers.in/dashboard/")
        
        if Path('config_example.env').exists():
            print("\n💡 You can copy the example file:")
            print("   cp config_example.env .env")
        
        return False
    
    if not CONFIG_AVAILABLE:
        print("ERROR: Could not load configuration from config.py")
        return False
    
    try:
        # Validate configuration using the config module
        if config.validate_config():
            print("OK: Configuration is valid!")
            return True
        else:
            print("❌ Configuration validation failed")
            print("Please check your .env file and ensure all required values are set")
            return False
        
    except Exception as e:
        print(f"ERROR: Error validating configuration: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n>> Creating directories...")
    
    directories = ['templates', 'static/css', 'static/js']
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  OK: {directory}")

def display_startup_info(port, debug):
    """Display startup information"""
    print("\n" + "="*60)
    print("FYERS TRADING DASHBOARD")
    print("="*60)
    print(f"Application URL: http://localhost:{port}")
    print(f"Debug mode: {'ON' if debug else 'OFF'}")
    print(f"Port: {port}")
    print("="*60)
    print("\nQuick Start Guide:")
    print("1. Open http://localhost:{} in your browser".format(port))
    print("2. Click 'Login with Fyers'")
    print("3. Enter your Fyers credentials")
    print("4. Start trading!")
    print("\nUseful Links:")
    print("  - Fyers API Docs: https://myapi.fyers.in/docsv3")
    print("  - Fyers Dashboard: https://myapi.fyers.in/dashboard/")
    print("\nKeyboard Shortcuts (in app):")
    print("  - Ctrl+D: Dashboard")
    print("  - Ctrl+T: Trading")
    print("  - Ctrl+O: Orders")
    print("  - Ctrl+M: Market Data")
    print("  - Ctrl+V: Volume Screener")
    print("  - Ctrl+L: Stock List")
    print("\nPress Ctrl+C to stop the server")
    print("="*60)

def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='Fyers Trading Dashboard Startup Script',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    # Get defaults from config if available
    default_port = config.PORT if CONFIG_AVAILABLE else 3000
    default_debug = config.DEBUG if CONFIG_AVAILABLE else True
    
    parser.add_argument(
        '--port', 
        type=int, 
        default=default_port,
        help=f'Port to run the application on (default: {default_port})'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        default=default_debug,
        help=f'Run in debug mode (default: {default_debug})'
    )
    
    parser.add_argument(
        '--no-debug',
        action='store_true',
        help='Disable debug mode'
    )
    
    args = parser.parse_args()
    
    # Handle debug flag
    debug = args.debug and not args.no_debug
    
    print("Fyers Trading Dashboard - Starting Up...")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check configuration
    if not check_configuration():
        print("\nWARNING: Please configure the application before running.")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Display startup info
    display_startup_info(args.port, debug)
    
    # Start the application
    try:
        # Import and run the Flask app
        from app import app
        
        # Get host from config if available
        host = config.HOST if CONFIG_AVAILABLE else '0.0.0.0'
        
        app.run(
            host=host,
            port=args.port,
            debug=debug,
            use_reloader=debug
        )
    except ImportError as e:
        print(f"ERROR: Error importing app: {e}")
        print("Make sure app.py exists and is properly configured.")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nShutting down the server...")
        print("Thank you for using Fyers Trading Dashboard!")
        sys.exit(0)
    except Exception as e:
        print(f"ERROR: Error starting application: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
