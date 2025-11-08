# Configuration Setup Guide

## 🔧 Quick Setup

1. **Copy the example configuration:**
   ```bash
   cp config_example.env .env
   ```

2. **Edit the `.env` file with your actual credentials:**
   ```bash
   # Open .env in your favorite editor
   notepad .env
   # or
   nano .env
   ```

3. **Fill in your Fyers API credentials:**
   - Get your credentials from: https://myapi.fyers.in/dashboard/
   - Create a new app or use existing one
   - Set redirect URI to: `http://127.0.0.1:3000/auth/callback`

## 📋 Required Configuration

### **Fyers API Settings**
```env
FYERS_CLIENT_ID=your_actual_client_id_here
FYERS_SECRET_KEY=your_actual_secret_key_here
FYERS_REDIRECT_URI=http://127.0.0.1:3000/auth/callback
```

### **Flask Settings**
```env
FLASK_SECRET_KEY=generate_a_random_secret_key_here
FLASK_DEBUG=True
FLASK_PORT=3000
```

## 🔐 Security Notes

- **Never commit `.env` file to version control**
- The `.env` file is already in `.gitignore`
- Generate a strong secret key for production
- Keep your Fyers credentials secure

## 🎯 Example `.env` file

```env
# Fyers API Configuration
FYERS_CLIENT_ID=DD4VBOCE5K-100
FYERS_SECRET_KEY=your_secret_key_here
FYERS_REDIRECT_URI=http://127.0.0.1:3000/auth/callback

# Flask Configuration  
FLASK_SECRET_KEY=your-random-secret-key-here
FLASK_DEBUG=True
FLASK_PORT=3000

# Optional: Logging
LOG_LEVEL=DEBUG

# Optional: Cache Settings
CACHE_DURATION_HOURS=1
CACHE_FILE=fyers_symbols_cache.json
```

## ✅ Verify Configuration

Run the application to check if configuration is valid:
```bash
python run.py
```

The startup script will validate your configuration and show any missing or invalid settings.

## 🔍 Troubleshooting

### "Configuration validation failed"
- Check that all required variables are set in `.env`
- Ensure no placeholder values like `your_client_id_here`
- Verify Fyers credentials are correct

### "Could not load configuration"
- Make sure `config.py` exists
- Check that `.env` file exists and is readable
- Verify `.env` file syntax (no quotes around values)

### "Authentication failed"
- Double-check your Fyers Client ID and Secret Key
- Ensure redirect URI matches exactly in Fyers dashboard
- Verify your Fyers app is active and approved
