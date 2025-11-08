# 📈 Fyers Trading Dashboard

A comprehensive web-based trading dashboard for the Fyers API v3, built with Flask and featuring advanced volume screening capabilities.

## ✨ Features

- **🔐 Secure Authentication** - OAuth 2.0 integration with Fyers API
- **📊 Stock Volume Scanner** - Advanced volume analysis with customizable filters
- **🎯 Index-wise Filtering** - Scan by Nifty 50, Bank Nifty, IT, Auto, Pharma, FMCG, Metal sectors
- **📋 Comprehensive Stock List** - View current and previous week volume data
- **⚙️ Flexible Configuration** - Environment-based configuration system
- **🎨 Modern UI** - Bootstrap-based responsive interface
- **📱 Mobile Friendly** - Works great on all devices

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Fyers API credentials (get from [Fyers Dashboard](https://myapi.fyers.in/dashboard/))

### Installation

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd FyresTradeAPI
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your credentials**
   ```bash
   cp config_example.env .env
   ```
   
   Edit `.env` with your actual Fyers API credentials:
   ```env
   FYERS_CLIENT_ID=your_client_id_here
   FYERS_SECRET_KEY=your_secret_key_here
   FYERS_REDIRECT_URI=http://127.0.0.1:3000/auth/callback
   FLASK_SECRET_KEY=your_random_secret_key_here
   ```

4. **Run the application**
   ```bash
   python run.py
   ```

5. **Open your browser**
   - Navigate to: http://localhost:3000
   - Login with your Fyers credentials
   - Start trading and analyzing!

## 📊 Volume Scanner Features

### **Index/Sector Filtering**
- **Nifty 50** (50 stocks) - Large-cap blue-chip stocks
- **Bank Nifty** (12 stocks) - Banking sector focus
- **IT Sector** (10 stocks) - Technology companies
- **Auto Sector** (15 stocks) - Automotive industry
- **Pharma Sector** (10 stocks) - Pharmaceutical companies
- **FMCG Sector** (10 stocks) - Consumer goods
- **Metal Sector** (10 stocks) - Mining and metals
- **All NSE Stocks** (~500 stocks) - Complete market scan

### **Flexible Scanning Options**
- **Time Frames**: Daily, Weekly, Bi-weekly, Monthly, Custom
- **Volume Thresholds**: 50% to 1000% (0.5x to 10x)
- **Stock Limits**: 10, 25, 50, 100, 200, or All available
- **Smart Caching**: 1-hour cache for symbol data

## 🔧 Configuration

All sensitive configuration is managed through environment variables:

```env
# Required Settings
FYERS_CLIENT_ID=your_fyers_client_id
FYERS_SECRET_KEY=your_fyers_secret_key
FYERS_REDIRECT_URI=http://127.0.0.1:3000/auth/callback
FLASK_SECRET_KEY=your_random_secret_key

# Optional Settings
FLASK_DEBUG=True
FLASK_PORT=3000
CACHE_DURATION_HOURS=1
LOG_LEVEL=DEBUG
```

See [README_CONFIG.md](README_CONFIG.md) for detailed configuration guide.

## 📁 Project Structure

```
FyresTradeAPI/
├── app.py                 # Main Flask application
├── config.py              # Configuration management
├── run.py                 # Application startup script
├── requirements.txt       # Python dependencies
├── .env                   # Your credentials (not in git)
├── config_example.env     # Configuration template
├── templates/             # HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── volume_screener.html
│   └── stock_list.html
├── static/                # CSS, JS, images
│   ├── css/
│   └── js/
└── README.md              # This file
```

## 🛡️ Security

- **Environment Variables**: All secrets stored in `.env` file
- **Git Ignored**: Sensitive files automatically excluded
- **Session Security**: Secure Flask session management
- **API Security**: Proper OAuth 2.0 implementation

## 🔗 API Endpoints

- `/` - Dashboard home
- `/auth/start` - Begin Fyers authentication
- `/auth/callback` - Handle Fyers callback
- `/volume-screener` - Volume analysis tool
- `/stock-list` - Comprehensive stock listing
- `/api/volume_screener` - Volume screening API
- `/api/stock_volume_list` - Stock data API

## 🎯 Keyboard Shortcuts

- **Ctrl+D**: Dashboard
- **Ctrl+T**: Trading
- **Ctrl+O**: Orders  
- **Ctrl+M**: Market Data
- **Ctrl+V**: Volume Screener
- **Ctrl+L**: Stock List

## 📈 Screenshots

*Add screenshots of your dashboard here*

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This software is for educational and personal use only. Trading in financial markets involves risk. Use at your own discretion and ensure compliance with all applicable regulations.

## 🆘 Support

- Check [README_CONFIG.md](README_CONFIG.md) for configuration help
- Review the code comments for implementation details
- Ensure your Fyers API app is properly configured

---

**Happy Trading! 📈💰**