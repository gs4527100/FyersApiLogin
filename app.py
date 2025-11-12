from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from fyers_apiv3 import fyersModel
import os
import json
from datetime import datetime, timedelta
from config import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# Fyers API Configuration loaded from config file
FYERS_CONFIG = {
    'client_id': config.FYERS_CLIENT_ID,
    'secret_key': config.FYERS_SECRET_KEY,
    'redirect_uri': config.FYERS_REDIRECT_URI,
    'grant_type': 'authorization_code',
    'response_type': 'code',
    'state': 'fyres_webapp'
}

@app.route('/')
def index():
    """Home page - redirect to login if not authenticated"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login')
def login():
    """Login page"""
    return render_template('login.html')

@app.route('/auth/start')
def auth_start():
    """Start the OAuth authentication process"""
    try:
        # Create session model
        app_session = fyersModel.SessionModel(
            client_id=FYERS_CONFIG['client_id'],
            redirect_uri=FYERS_CONFIG['redirect_uri'],
            response_type=FYERS_CONFIG['response_type'],
            state=FYERS_CONFIG['state'],
            secret_key=FYERS_CONFIG['secret_key'],
            grant_type=FYERS_CONFIG['grant_type']
        )
        
        # Generate auth URL
        auth_url = app_session.generate_authcode()
        
        return redirect(auth_url)
    except Exception as e:
        flash(f'Authentication error: {str(e)}', 'error')
        return redirect(url_for('login'))

@app.route('/auth/callback')
def auth_callback():
    """Handle OAuth callback and generate access token"""
    try:
        # Fyers sends the actual JWT token in 'auth_code' parameter
        auth_code = request.args.get('auth_code')
        state = request.args.get('state')
        
        # Debug: Print all received parameters (remove in production)
        print("DEBUG: Callback parameters:", dict(request.args))
        print("DEBUG: Auth code:", auth_code)
        
        if not auth_code:
            flash('Authorization code not received. Please try logging in again.', 'error')
            print("ERROR: No auth code received")
            return redirect(url_for('login'))
        
        # Create new session model for token generation
        app_session = fyersModel.SessionModel(
            client_id=FYERS_CONFIG['client_id'],
            redirect_uri=FYERS_CONFIG['redirect_uri'],
            response_type=FYERS_CONFIG['response_type'],
            state=FYERS_CONFIG['state'],
            secret_key=FYERS_CONFIG['secret_key'],
            grant_type=FYERS_CONFIG['grant_type']
        )
        
        app_session.set_token(auth_code)
        response = app_session.generate_token()
        
        # Debug: Print response (remove in production)
        print("DEBUG: Token response:", response)
        
        if response and 'access_token' in response:
            session['access_token'] = response['access_token']
            session['client_id'] = FYERS_CONFIG['client_id']
            flash('Login successful!', 'success')
            print("SUCCESS: Login completed successfully")
            return redirect(url_for('dashboard'))
        else:
            error_msg = f'Token generation failed: {response}'
            flash(error_msg, 'error')
            print("ERROR:", error_msg)
            return redirect(url_for('login'))
            
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print("ERROR: Exception in auth_callback:")
        print(error_details)
        flash(f'Authentication error: {str(e)}', 'error')
        return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    """Main dashboard page"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    
    try:
        fyers = get_fyers_client()
        
        # Get user data
        profile = fyers.get_profile()
        funds = fyers.funds()
        holdings = fyers.holdings()
        positions = fyers.positions()
        
        return render_template('dashboard.html', 
                             profile=profile, 
                             funds=funds, 
                             holdings=holdings, 
                             positions=positions)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('dashboard.html')

@app.route('/trading')
def trading():
    """Trading page for placing orders"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    return render_template('trading.html')

@app.route('/orders')
def orders():
    """Orders page showing orderbook and tradebook"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    
    try:
        fyers = get_fyers_client()
        orderbook = fyers.orderbook()
        tradebook = fyers.tradebook()
        
        return render_template('orders.html', orderbook=orderbook, tradebook=tradebook)
    except Exception as e:
        flash(f'Error loading orders: {str(e)}', 'error')
        return render_template('orders.html')

@app.route('/market-data')
def market_data():
    """Market data page for quotes and charts"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    return render_template('market_data.html')

@app.route('/volume-screener')
def volume_screener():
    """Volume screener page to find stocks with 2x weekly volume"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    return render_template('volume_screener.html')

@app.route('/first15-break-scanner')
def first15_break_scanner_page():
    """Page for First 15-minute High/Low Breakout/Breakdown scanner"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    return render_template('first15_break_scanner.html')

@app.route('/stock-list')
def stock_list():
    """Stock list page with volume data"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    return render_template('stock_list.html')

# API Routes
@app.route('/api/place_order', methods=['POST'])
def api_place_order():
    """API endpoint to place an order"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        fyers = get_fyers_client()
        order_data = request.json
        
        # Validate required fields
        required_fields = ['symbol', 'qty', 'type', 'side', 'productType']
        for field in required_fields:
            if field not in order_data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        result = fyers.place_order(order_data)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_quotes', methods=['POST'])
def api_get_quotes():
    """API endpoint to get market quotes"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        fyers = get_fyers_client()
        symbols = request.json.get('symbols', '')
        
        if not symbols:
            return jsonify({'error': 'No symbols provided'}), 400
        
        result = fyers.quotes({'symbols': symbols})
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_history', methods=['POST'])
def api_get_history():
    """API endpoint to get historical data"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        fyers = get_fyers_client()
        data = request.json
        
        # Set default values if not provided
        if 'date_format' not in data:
            data['date_format'] = '0'
        if 'cont_flag' not in data:
            data['cont_flag'] = '1'
        
        result = fyers.history(data)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/cancel_order', methods=['POST'])
def api_cancel_order():
    """API endpoint to cancel an order"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        fyers = get_fyers_client()
        order_id = request.json.get('id')
        
        if not order_id:
            return jsonify({'error': 'Order ID required'}), 400
        
        result = fyers.cancel_order({'id': order_id})
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/modify_order', methods=['POST'])
def api_modify_order():
    """API endpoint to modify an order"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        fyers = get_fyers_client()
        modify_data = request.json
        
        # Validate required fields
        required_fields = ['id']
        for field in required_fields:
            if field not in modify_data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        result = fyers.modify_order(modify_data)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_depth', methods=['POST'])
def api_get_depth():
    """API endpoint to get market depth"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        fyers = get_fyers_client()
        data = request.json
        
        symbol = data.get('symbol')
        if not symbol:
            return jsonify({'error': 'Symbol required'}), 400
        
        # Set default ohlcv_flag if not provided
        if 'ohlcv_flag' not in data:
            data['ohlcv_flag'] = '1'
        
        result = fyers.depth(data)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/exit_position', methods=['POST'])
def api_exit_position():
    """API endpoint to exit a position"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        fyers = get_fyers_client()
        position_id = request.json.get('id')
        
        if not position_id:
            return jsonify({'error': 'Position ID required'}), 400
        
        result = fyers.exit_positions({'id': position_id})
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def get_filtered_stock_symbols(index_filter='all'):
    """Get stock symbols based on index filter"""
    
    # Define index-wise stock lists
    nifty_50 = [
        'NSE:RELIANCE-EQ', 'NSE:TCS-EQ', 'NSE:HDFCBANK-EQ', 'NSE:INFY-EQ', 'NSE:HINDUNILVR-EQ',
        'NSE:ITC-EQ', 'NSE:SBIN-EQ', 'NSE:BHARTIARTL-EQ', 'NSE:KOTAKBANK-EQ', 'NSE:BAJFINANCE-EQ',
        'NSE:WIPRO-EQ', 'NSE:TECHM-EQ', 'NSE:HCLTECH-EQ', 'NSE:ASIANPAINT-EQ', 'NSE:TITAN-EQ',
        'NSE:MARUTI-EQ', 'NSE:LT-EQ', 'NSE:ULTRACEMCO-EQ', 'NSE:TATASTEEL-EQ', 'NSE:NTPC-EQ',
        'NSE:ONGC-EQ', 'NSE:POWERGRID-EQ', 'NSE:SUNPHARMA-EQ', 'NSE:AXISBANK-EQ', 'NSE:ICICIBANK-EQ',
        'NSE:COALINDIA-EQ', 'NSE:NESTLEIND-EQ', 'NSE:JSWSTEEL-EQ', 'NSE:TATACONSUM-EQ', 'NSE:DRREDDY-EQ',
        'NSE:CIPLA-EQ', 'NSE:BRITANNIA-EQ', 'NSE:APOLLOHOSP-EQ', 'NSE:HEROMOTOCO-EQ', 'NSE:DIVISLAB-EQ',
        'NSE:EICHERMOT-EQ', 'NSE:BAJAJFINSV-EQ', 'NSE:HINDALCO-EQ', 'NSE:GRASIM-EQ', 'NSE:INDUSINDBK-EQ',
        'NSE:BPCL-EQ', 'NSE:TATAMOTORS-EQ', 'NSE:ADANIENT-EQ', 'NSE:SHRIRAMFIN-EQ', 'NSE:TRENT-EQ',
        'NSE:BAJAJ-AUTO-EQ', 'NSE:M&M-EQ', 'NSE:LTIM-EQ', 'NSE:ADANIPORTS-EQ', 'NSE:HDFCLIFE-EQ'
    ]
    
    bank_nifty = [
        'NSE:HDFCBANK-EQ', 'NSE:ICICIBANK-EQ', 'NSE:AXISBANK-EQ', 'NSE:KOTAKBANK-EQ', 'NSE:SBIN-EQ',
        'NSE:INDUSINDBK-EQ', 'NSE:BANDHANBNK-EQ', 'NSE:FEDERALBNK-EQ', 'NSE:IDFCFIRSTB-EQ', 'NSE:PNB-EQ',
        'NSE:AUBANK-EQ', 'NSE:BANKBARODA-EQ'
    ]
    
    nifty_auto = [
        'NSE:MARUTI-EQ', 'NSE:M&M-EQ', 'NSE:BAJAJ-AUTO-EQ', 'NSE:TATAMOTORS-EQ', 'NSE:HEROMOTOCO-EQ',
        'NSE:EICHERMOT-EQ', 'NSE:TVSMOTOR-EQ', 'NSE:ASHOKLEY-EQ', 'NSE:MOTHERSON-EQ', 'NSE:BOSCHLTD-EQ',
        'NSE:BHARATFORG-EQ', 'NSE:EXIDEIND-EQ', 'NSE:MRF-EQ', 'NSE:BALKRISIND-EQ', 'NSE:APOLLOTYRE-EQ'
    ]
    
    nifty_it = [
        'NSE:TCS-EQ', 'NSE:INFY-EQ', 'NSE:WIPRO-EQ', 'NSE:TECHM-EQ', 'NSE:HCLTECH-EQ',
        'NSE:LTIM-EQ', 'NSE:COFORGE-EQ', 'NSE:MPHASIS-EQ', 'NSE:MINDTREE-EQ', 'NSE:PERSISTENT-EQ'
    ]
    
    nifty_pharma = [
        'NSE:SUNPHARMA-EQ', 'NSE:DRREDDY-EQ', 'NSE:CIPLA-EQ', 'NSE:DIVISLAB-EQ', 'NSE:LUPIN-EQ',
        'NSE:BIOCON-EQ', 'NSE:CADILAHC-EQ', 'NSE:AUROPHARMA-EQ', 'NSE:ALKEM-EQ', 'NSE:TORNTPHARM-EQ'
    ]
    
    nifty_fmcg = [
        'NSE:HINDUNILVR-EQ', 'NSE:ITC-EQ', 'NSE:NESTLEIND-EQ', 'NSE:BRITANNIA-EQ', 'NSE:TATACONSUM-EQ',
        'NSE:DABUR-EQ', 'NSE:GODREJCP-EQ', 'NSE:MARICO-EQ', 'NSE:COLPAL-EQ', 'NSE:UBL-EQ'
    ]
    
    nifty_metal = [
        'NSE:TATASTEEL-EQ', 'NSE:JSWSTEEL-EQ', 'NSE:HINDALCO-EQ', 'NSE:COALINDIA-EQ', 'NSE:VEDL-EQ',
        'NSE:NMDC-EQ', 'NSE:JINDALSTEL-EQ', 'NSE:SAIL-EQ', 'NSE:NATIONALUM-EQ', 'NSE:HINDZINC-EQ'
    ]
    
    # Filter based on selection
    if index_filter == 'nifty50':
        return nifty_50
    elif index_filter == 'banknifty':
        return bank_nifty
    elif index_filter == 'auto':
        return nifty_auto
    elif index_filter == 'it':
        return nifty_it
    elif index_filter == 'pharma':
        return nifty_pharma
    elif index_filter == 'fmcg':
        return nifty_fmcg
    elif index_filter == 'metal':
        return nifty_metal
    elif index_filter == 'nifty100':
        # Combine multiple indices for Nifty 100 approximation
        return list(set(nifty_50 + bank_nifty + nifty_auto + nifty_it[:5] + nifty_pharma[:5]))
    elif index_filter == 'all':
        # Get all available stocks from Fyers master data
        all_symbols = get_equity_symbols_from_fyers()
        if all_symbols:
            return all_symbols
        else:
            # Fallback to comprehensive list
            return list(set(nifty_50 + bank_nifty + nifty_auto + nifty_it + nifty_pharma + nifty_fmcg + nifty_metal))
    else:
        # Default to Nifty 50
        return nifty_50

def get_equity_symbols_from_fyers():
    """Fetch equity symbols from Fyers symbol master data"""
    try:
        import requests
        import json
        from datetime import datetime, timedelta
        
        # Check if we have cached symbols (cache duration from config)
        cache_file = config.CACHE_FILE
        cache_duration = timedelta(hours=config.CACHE_DURATION_HOURS)
        
        try:
            import os
            if os.path.exists(cache_file):
                cache_stat = os.stat(cache_file)
                cache_time = datetime.fromtimestamp(cache_stat.st_mtime)
                if datetime.now() - cache_time < cache_duration:
                    print("DEBUG: Using cached Fyers symbols")
                    with open(cache_file, 'r') as f:
                        return json.load(f)
        except Exception as cache_error:
            print(f"DEBUG: Cache read error: {cache_error}")
        
        print("DEBUG: Fetching fresh symbols from Fyers API")
        
        # Fetch symbol master from Fyers
        url = 'https://public.fyers.in/sym_details/NSE_FO_sym_master.json'
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        symbol_data = response.json()
        print(f"DEBUG: Fetched {len(symbol_data)} total symbols from Fyers")
        
        # Filter for equity symbols (ending with -EQ) and active trading
        equity_symbols = []
        
        for symbol_key, symbol_info in symbol_data.items():
            try:
                # Check if it's an equity symbol
                if (symbol_info.get('symTicker', '').endswith('-EQ') and 
                    symbol_info.get('exchange') == 10 and  # NSE
                    symbol_info.get('segment') == 10 and   # Cash segment
                    symbol_info.get('tradeStatus') == 1):   # Active trading
                    
                    symbol_ticker = symbol_info.get('symTicker')
                    if symbol_ticker and 'NSE:' in symbol_ticker:
                        equity_symbols.append(symbol_ticker)
                        
            except Exception as symbol_error:
                continue
        
        # Remove duplicates and sort by symbol name
        equity_symbols = sorted(list(set(equity_symbols)))
        
        print(f"DEBUG: Filtered to {len(equity_symbols)} equity symbols")
        
        # Cache the symbols
        try:
            with open(cache_file, 'w') as f:
                json.dump(equity_symbols, f)
            print("DEBUG: Cached symbols for future use")
        except Exception as cache_write_error:
            print(f"DEBUG: Cache write error: {cache_write_error}")
        
        # Limit to reasonable number for performance (top 500 by name)
        return equity_symbols[:500] if len(equity_symbols) > 500 else equity_symbols
        
    except requests.exceptions.RequestException as req_error:
        print(f"ERROR: Network error fetching Fyers symbols: {req_error}")
        return None
    except json.JSONDecodeError as json_error:
        print(f"ERROR: JSON parsing error: {json_error}")
        return None
    except Exception as e:
        print(f"ERROR: Unexpected error fetching Fyers symbols: {e}")
        return None

@app.route('/api/volume_screener', methods=['POST'])
def api_volume_screener():
    """API endpoint to screen stocks by volume criteria with custom parameters"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        # Parse request data
        request_data = request.get_json() or {}
        
        # Get configuration parameters with defaults
        volume_threshold = request_data.get('volume_threshold', 2.0)  # Default 2x (200%)
        time_frame = request_data.get('time_frame', 'weekly')
        custom_days = request_data.get('custom_days', 7)
        stock_limit = request_data.get('stock_limit', 10)
        
        print(f"DEBUG: Screener config - threshold: {volume_threshold}, timeframe: {time_frame}, days: {custom_days}, limit: {stock_limit}")
        
        fyers = get_fyers_client()
        
        # Get index filter preference
        index_filter = request_data.get('index_filter', 'all')
        
        print(f"DEBUG: Index filter: {index_filter}")
        
        # Get stock symbols based on index filter
        stock_symbols = get_filtered_stock_symbols(index_filter)
        
        print(f"DEBUG: Using {len(stock_symbols)} stock symbols from Fyers master data")
        
        volume_results = []
        
        # Get current timestamp and calculate date ranges based on time frame
        from datetime import datetime, timedelta
        import time
        
        now = datetime.now()
        
        # Calculate periods based on time frame
        if time_frame == 'daily':
            current_period_days = 1
            period_days = 1
        elif time_frame == 'weekly':
            current_period_days = 7
            period_days = 7
        elif time_frame == 'biweekly':
            current_period_days = 14
            period_days = 14
        elif time_frame == 'monthly':
            current_period_days = 30
            period_days = 30
        elif time_frame == 'custom':
            current_period_days = custom_days
            period_days = custom_days
        else:
            current_period_days = 7  # Default to weekly
            period_days = 7
        
        # Calculate date ranges
        current_period_start = now - timedelta(days=current_period_days)
        previous_period_start = now - timedelta(days=current_period_days * 2)
        previous_period_end = now - timedelta(days=current_period_days)
        
        # Convert to timestamps
        current_period_start_ts = int(current_period_start.timestamp())
        previous_period_start_ts = int(previous_period_start.timestamp())
        previous_period_end_ts = int(previous_period_end.timestamp())
        current_time_ts = int(now.timestamp())
        
        print(f"DEBUG: Time periods - Current: {current_period_start} to {now}, Previous: {previous_period_start} to {previous_period_end}")
        
        # Select stocks based on limit
        stocks_to_screen = stock_symbols[:stock_limit]
        
        for symbol in stocks_to_screen:
            try:
                # Get current period data
                current_period_data = {
                    "symbol": symbol,
                    "resolution": "D",
                    "date_format": "0",
                    "range_from": str(current_period_start_ts),
                    "range_to": str(current_time_ts),
                    "cont_flag": "1"
                }
                
                # Get previous period data  
                previous_period_data = {
                    "symbol": symbol,
                    "resolution": "D", 
                    "date_format": "0",
                    "range_from": str(previous_period_start_ts),
                    "range_to": str(previous_period_end_ts),
                    "cont_flag": "1"
                }
                
                current_period_response = fyers.history(current_period_data)
                previous_period_response = fyers.history(previous_period_data)
                
                if (current_period_response and current_period_response.get('s') == 'ok' and 
                    current_period_response.get('code') == 200 and 'candles' in current_period_response and 
                    previous_period_response and previous_period_response.get('s') == 'ok' and 
                    previous_period_response.get('code') == 200 and 'candles' in previous_period_response):
                    
                    # Calculate total volumes
                    current_period_volume = sum(candle[5] for candle in current_period_response['candles'])
                    previous_period_volume = sum(candle[5] for candle in previous_period_response['candles'])
                    
                    if previous_period_volume > 0:
                        volume_ratio = current_period_volume / previous_period_volume
                        
                        # Check if volume meets the custom threshold
                        if volume_ratio >= volume_threshold:
                            # Get current price for additional info
                            quote_data = fyers.quotes({"symbols": symbol})
                            current_price = 0
                            price_change = 0
                            
                            if quote_data and 'd' in quote_data and len(quote_data['d']) > 0:
                                current_price = quote_data['d'][0]['v']['lp']
                                price_change = quote_data['d'][0]['v']['ch']
                            
                            volume_results.append({
                                'symbol': symbol,
                                'company_name': symbol.replace('NSE:', '').replace('-EQ', ''),
                                'current_period_volume': current_period_volume,
                                'previous_period_volume': previous_period_volume,
                                'current_week_volume': current_period_volume,  # Keep for compatibility
                                'previous_week_volume': previous_period_volume,  # Keep for compatibility
                                'volume_ratio': round(volume_ratio, 2),
                                'current_price': current_price,
                                'price_change': price_change,
                                'percentage_increase': round((volume_ratio - 1) * 100, 1)
                            })
                
                # Small delay to avoid API rate limits
                time.sleep(0.1)
                
            except Exception as stock_error:
                print(f"Error processing {symbol}: {stock_error}")
                continue
        
        # Sort by volume ratio (highest first)
        volume_results.sort(key=lambda x: x['volume_ratio'], reverse=True)
        
        return jsonify({
            'status': 'success',
            'data': volume_results,
            'total_stocks_screened': len(stocks_to_screen),
            'high_volume_stocks_found': len(volume_results),
            'configuration': {
                'volume_threshold': volume_threshold,
                'time_frame': time_frame,
                'period_days': period_days,
                'stock_limit': stock_limit,
                'index_filter': index_filter,
                'total_available_stocks': len(stock_symbols)
            }
        })
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print("ERROR: Volume screener failed:")
        print(error_details)
        return jsonify({'error': str(e)}), 500

@app.route('/api/stock_volume_list', methods=['POST'])
def api_stock_volume_list():
    """API endpoint to get stock list with current and previous week volume data"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        # Parse request data for pagination and limits
        request_data = request.get_json() or {}
        page = request_data.get('page', 1)
        limit = request_data.get('limit', 5)  # Default to 5 stocks per page for testing
        offset = (page - 1) * limit
        
        print(f"DEBUG: Fetching stock volume data - page: {page}, limit: {limit}")
        
        fyers = get_fyers_client()
        
        # Use complete Nifty 50 stock list
        print("DEBUG: Using Nifty 50 stock symbols")
        all_stock_symbols = [
            'NSE:RELIANCE-EQ', 'NSE:TCS-EQ', 'NSE:HDFCBANK-EQ', 'NSE:INFY-EQ', 'NSE:HINDUNILVR-EQ',
            'NSE:ITC-EQ', 'NSE:SBIN-EQ', 'NSE:BHARTIARTL-EQ', 'NSE:KOTAKBANK-EQ', 'NSE:BAJFINANCE-EQ',
            'NSE:WIPRO-EQ', 'NSE:TECHM-EQ', 'NSE:HCLTECH-EQ', 'NSE:ASIANPAINT-EQ', 'NSE:TITAN-EQ',
            'NSE:MARUTI-EQ', 'NSE:LT-EQ', 'NSE:ULTRACEMCO-EQ', 'NSE:TATASTEEL-EQ', 'NSE:NTPC-EQ',
            'NSE:ONGC-EQ', 'NSE:POWERGRID-EQ', 'NSE:SUNPHARMA-EQ', 'NSE:AXISBANK-EQ', 'NSE:ICICIBANK-EQ',
            'NSE:COALINDIA-EQ', 'NSE:NESTLEIND-EQ', 'NSE:JSWSTEEL-EQ', 'NSE:TATACONSUM-EQ', 'NSE:DRREDDY-EQ',
            'NSE:CIPLA-EQ', 'NSE:BRITANNIA-EQ', 'NSE:APOLLOHOSP-EQ', 'NSE:HEROMOTOCO-EQ', 'NSE:DIVISLAB-EQ',
            'NSE:EICHERMOT-EQ', 'NSE:BAJAJFINSV-EQ', 'NSE:HINDALCO-EQ', 'NSE:GRASIM-EQ', 'NSE:INDUSINDBK-EQ',
            'NSE:BPCL-EQ', 'NSE:TATAMOTORS-EQ', 'NSE:ADANIENT-EQ', 'NSE:SHRIRAMFIN-EQ', 'NSE:TRENT-EQ',
            'NSE:BAJAJ-AUTO-EQ', 'NSE:M&M-EQ', 'NSE:LTIM-EQ', 'NSE:ADANIPORTS-EQ', 'NSE:HDFCLIFE-EQ'
        ]
        
        # Uncomment this to use Fyers master data later
        # all_stock_symbols = get_equity_symbols_from_fyers()
        # 
        # if not all_stock_symbols:
        #     # Fallback to popular NSE stocks if API fails
        #     print("WARNING: Failed to fetch symbols from Fyers master, using fallback list")
        #     all_stock_symbols = [
        #         'NSE:RELIANCE-EQ', 'NSE:TCS-EQ', 'NSE:HDFCBANK-EQ', 'NSE:INFY-EQ', 'NSE:HINDUNILVR-EQ',
        #         'NSE:ITC-EQ', 'NSE:SBIN-EQ', 'NSE:BHARTIARTL-EQ', 'NSE:KOTAKBANK-EQ', 'NSE:BAJFINANCE-EQ',
        #         'NSE:WIPRO-EQ', 'NSE:TECHM-EQ', 'NSE:HCLTECH-EQ', 'NSE:ASIANPAINT-EQ', 'NSE:TITAN-EQ',
        #         'NSE:MARUTI-EQ', 'NSE:LT-EQ', 'NSE:ULTRACEMCO-EQ', 'NSE:TATASTEEL-EQ', 'NSE:NTPC-EQ'
        #     ]
        
        print(f"DEBUG: Available symbols count: {len(all_stock_symbols)}")
        print(f"DEBUG: First 10 symbols: {all_stock_symbols[:10]}")
        
        # Get stocks for current page
        stock_symbols = all_stock_symbols[offset:offset + limit]
        print(f"DEBUG: Processing symbols for page {page}: {stock_symbols}")
        
        # Calculate date ranges for current and previous week
        from datetime import datetime, timedelta
        import time
        
        now = datetime.now()
        current_week_start = now - timedelta(days=7)
        previous_week_start = now - timedelta(days=14)
        previous_week_end = now - timedelta(days=7)
        
        # Convert to timestamps
        current_week_start_ts = int(current_week_start.timestamp())
        previous_week_start_ts = int(previous_week_start.timestamp())
        previous_week_end_ts = int(previous_week_end.timestamp())
        current_time_ts = int(now.timestamp())
        
        # Check date ranges
        print(f"DEBUG: Date ranges - Current: {current_week_start} to {now}, Previous: {previous_week_start} to {previous_week_end}")
        print(f"DEBUG: Timestamps - Current: {current_week_start_ts} to {current_time_ts}, Previous: {previous_week_start_ts} to {previous_week_end_ts}")
        
        stock_data = []
        
        print(f"DEBUG: Processing {len(stock_symbols)} stocks for volume data")
        
        for symbol in stock_symbols:
            try:
                # Get current week data (using correct date_format: "0")
                current_week_data = {
                    "symbol": symbol,
                    "resolution": "D",
                    "date_format": "0",
                    "range_from": str(current_week_start_ts),
                    "range_to": str(current_time_ts),
                    "cont_flag": "1"
                }
                
                # Get previous week data (using correct date_format: "0")
                previous_week_data = {
                    "symbol": symbol,
                    "resolution": "D",
                    "date_format": "0",
                    "range_from": str(previous_week_start_ts),
                    "range_to": str(previous_week_end_ts),
                    "cont_flag": "1"
                }
                
                # Fetch historical data from Fyers
                current_week_response = fyers.history(current_week_data)
                previous_week_response = fyers.history(previous_week_data)
                
                # Debug logging
                print(f"DEBUG: {symbol} - Current week response: {current_week_response}")
                print(f"DEBUG: {symbol} - Previous week response: {previous_week_response}")
                
                # Initialize default values
                current_week_volume = 0
                previous_week_volume = 0
                current_price = 0
                volume_change = 0
                volume_change_percent = 0
                
                # Process current week data (check for successful response)
                if (current_week_response and current_week_response.get('s') == 'ok' and 
                    current_week_response.get('code') == 200 and 'candles' in current_week_response and 
                    current_week_response['candles']):
                    # Candle format: [timestamp, open, high, low, close, volume]
                    current_week_volume = sum(candle[5] for candle in current_week_response['candles'])
                    # Get latest price from last candle [close price - index 4]
                    current_price = current_week_response['candles'][-1][4]
                    print(f"DEBUG: {symbol} - Current week volume: {current_week_volume}, Price: {current_price}")
                else:
                    print(f"DEBUG: {symbol} - No current week data found or API error")
                
                # Process previous week data (check for successful response)
                if (previous_week_response and previous_week_response.get('s') == 'ok' and 
                    previous_week_response.get('code') == 200 and 'candles' in previous_week_response and 
                    previous_week_response['candles']):
                    # Candle format: [timestamp, open, high, low, close, volume]
                    previous_week_volume = sum(candle[5] for candle in previous_week_response['candles'])
                    print(f"DEBUG: {symbol} - Previous week volume: {previous_week_volume}")
                else:
                    print(f"DEBUG: {symbol} - No previous week data found or API error")
                
                # Try getting current price from quotes if history doesn't work
                if current_price == 0:
                    try:
                        quote_response = fyers.quotes({"symbols": symbol})
                        print(f"DEBUG: {symbol} - Quote response: {quote_response}")
                        if quote_response and 'd' in quote_response and len(quote_response['d']) > 0:
                            current_price = quote_response['d'][0]['v']['lp']
                            print(f"DEBUG: {symbol} - Quote price: {current_price}")
                    except Exception as quote_error:
                        print(f"DEBUG: {symbol} - Quote error: {quote_error}")
                        pass
                
                # Calculate volume change
                if previous_week_volume > 0:
                    volume_change = current_week_volume - previous_week_volume
                    volume_change_percent = (volume_change / previous_week_volume) * 100
                
                # Get company name (clean symbol)
                company_name = symbol.replace('NSE:', '').replace('-EQ', '')
                
                stock_info = {
                    'symbol': symbol,
                    'company_name': company_name,
                    'current_price': round(current_price, 2),
                    'current_week_volume': current_week_volume,
                    'previous_week_volume': previous_week_volume,
                    'volume_change': volume_change,
                    'volume_change_percent': round(volume_change_percent, 2),
                    'volume_ratio': round(current_week_volume / previous_week_volume, 2) if previous_week_volume > 0 else 0
                }
                
                stock_data.append(stock_info)
                
                # Small delay to avoid API rate limits
                time.sleep(0.05)
                
            except Exception as stock_error:
                print(f"Error processing {symbol}: {stock_error}")
                # Still add the stock with basic info
                company_name = symbol.replace('NSE:', '').replace('-EQ', '')
                stock_data.append({
                    'symbol': symbol,
                    'company_name': company_name,
                    'current_price': 0,
                    'current_week_volume': 0,
                    'previous_week_volume': 0,
                    'volume_change': 0,
                    'volume_change_percent': 0,
                    'volume_ratio': 0,
                    'error': True
                })
                continue
        
        # Calculate pagination info
        total_stocks = len(all_stock_symbols)
        total_pages = (total_stocks + limit - 1) // limit
        
        return jsonify({
            'status': 'success',
            'data': stock_data,
            'pagination': {
                'current_page': page,
                'total_pages': total_pages,
                'total_stocks': total_stocks,
                'stocks_per_page': limit,
                'has_next': page < total_pages,
                'has_prev': page > 1
            },
            'processed_count': len(stock_data),
            'date_range': {
                'current_week_start': current_week_start.strftime('%Y-%m-%d'),
                'previous_week_start': previous_week_start.strftime('%Y-%m-%d'),
                'previous_week_end': previous_week_end.strftime('%Y-%m-%d')
            }
        })
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print("ERROR: Stock volume list failed:")
        print(error_details)
        return jsonify({'error': str(e)}), 500

@app.route('/api/first15_break_scanner', methods=['POST'])
def api_first15_break_scanner():
    """API endpoint to find symbols breaking first 15-minute candle high/low with close confirmation"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    try:
        fyers = get_fyers_client()

        req = request.get_json() or {}
        index_filter = req.get('index_filter', 'nifty50')
        stock_limit = int(req.get('stock_limit', 50))
        break_preference = req.get('break_preference', 'all')  # 'all' | 'breakout' | 'breakdown'
        breakout_open_condition = req.get('breakout_open_condition', 'equals_prev_high')  # 'equals_prev_high' | 'ge_prev_high' | 'none'
        breakdown_open_condition = req.get('down_open_condition', None) or req.get('breakdown_open_condition', 'lt_prev_low')  # 'lt_prev_low' | 'le_prev_low' | 'equals_prev_low' | 'none'
        tol = float(req.get('tolerance', 0.01))

        symbols = get_filtered_stock_symbols(index_filter) or []
        if stock_limit > 0:
            symbols = symbols[:stock_limit]

        from datetime import datetime
        import time as time_mod

        now = datetime.now()
        today_midnight = datetime(now.year, now.month, now.day, 0, 0, 0)
        session_start = datetime(now.year, now.month, now.day, 9, 15, 0)
        range_from_ts = int(today_midnight.timestamp())
        range_to_ts = int(now.timestamp())
        session_start_ts = int(session_start.timestamp())

        results = []

        for symbol in symbols:
            try:
                hist_req = {
                    "symbol": symbol,
                    "resolution": "15",
                    "date_format": "0",
                    "range_from": str(range_from_ts),
                    "range_to": str(range_to_ts),
                    "cont_flag": "1"
                }
                hist_res = fyers.history(hist_req)

                if not hist_res or hist_res.get('s') != 'ok' or hist_res.get('code') != 200 or 'candles' not in hist_res:
                    continue

                candles = hist_res['candles']
                if not candles:
                    continue

                todays_candles = [c for c in candles if c and isinstance(c, list) and len(c) >= 6 and int(c[0]) >= range_from_ts]
                if not todays_candles:
                    continue

                first_candle = None
                for c in todays_candles:
                    if int(c[0]) >= session_start_ts:
                        first_candle = c
                        break
                if first_candle is None:
                    first_candle = todays_candles[0]

                first_high = float(first_candle[2])
                first_low = float(first_candle[3])

                last_candle = todays_candles[-1]
                last_close = float(last_candle[4])

                # Get previous day's high/low and today's open from daily data
                prev_high = None
                prev_low = None
                today_open = float(first_candle[1])  # fallback to first 15m open
                try:
                    # Pull last few daily candles to safely get prev day around weekends/holidays
                    daily_req = {
                        "symbol": symbol,
                        "resolution": "D",
                        "date_format": "0",
                        "range_from": str(int((now - timedelta(days=10)).timestamp())),
                        "range_to": str(range_to_ts),
                        "cont_flag": "1"
                    }
                    daily_res = fyers.history(daily_req)
                    if daily_res and daily_res.get('s') == 'ok' and daily_res.get('code') == 200 and 'candles' in daily_res:
                        d_candles = daily_res['candles']
                        if d_candles:
                            # Identify today's candle if present
                            todays_daily = None
                            for dc in reversed(d_candles):
                                if int(dc[0]) >= range_from_ts:
                                    todays_daily = dc
                                    break
                            if todays_daily:
                                today_open = float(todays_daily[1])
                                # prev day is the candle immediately before today's
                                idx_today = d_candles.index(todays_daily)
                                if idx_today - 1 >= 0:
                                    prev_c = d_candles[idx_today - 1]
                                    prev_high = float(prev_c[2])
                                    prev_low = float(prev_c[3])
                            else:
                                # Market not started yet or API not returned today's D candle; take last as prev day
                                prev_c = d_candles[-1]
                                prev_high = float(prev_c[2])
                                prev_low = float(prev_c[3])
                                # keep today_open from first 15m
                except Exception:
                    pass

                # If we couldn't fetch previous day levels, skip symbol since condition cannot be evaluated
                if prev_high is None or prev_low is None:
                    continue

                direction = None
                if last_close >= first_high:
                    direction = 'BREAKOUT'
                elif last_close <= first_low:
                    direction = 'BREAKDOWN'
                else:
                    continue

                # Filter by desired direction
                if break_preference == 'breakout' and direction != 'BREAKOUT':
                    continue
                if break_preference == 'breakdown' and direction != 'BREAKDOWN':
                    continue

                # Additional condition on open vs previous day's levels (user-configurable)
                if direction == 'BREAKOUT':
                    if breakout_open_condition == 'equals_prev_high':
                        if abs(today_open - prev_high) > tol:
                            continue
                    elif breakout_open_condition == 'ge_prev_high':
                        if not (today_open >= prev_high - tol):
                            continue
                    elif breakout_open_condition == 'none':
                        pass
                elif direction == 'BREAKDOWN':
                    if breakdown_open_condition == 'lt_prev_low':
                        if not (today_open < prev_low - tol):
                            continue
                    elif breakdown_open_condition == 'le_prev_low':
                        if not (today_open <= prev_low + tol):
                            continue
                    elif breakdown_open_condition == 'equals_prev_low':
                        if abs(today_open - prev_low) > tol:
                            continue
                    elif breakdown_open_condition == 'none':
                        pass

                current_price = last_close
                try:
                    q = fyers.quotes({"symbols": symbol})
                    if q and 'd' in q and len(q['d']) > 0 and 'v' in q['d'][0] and 'lp' in q['d'][0]['v']:
                        current_price = float(q['d'][0]['v']['lp'])
                except Exception:
                    pass

                results.append({
                    "symbol": symbol,
                    "company_name": symbol.replace('NSE:', '').replace('-EQ', ''),
                    "first15_high": round(first_high, 2),
                    "first15_low": round(first_low, 2),
                    "prev_day_high": round(prev_high, 2),
                    "prev_day_low": round(prev_low, 2),
                    "today_open": round(today_open, 2),
                    "last_close": round(last_close, 2),
                    "current_price": round(current_price, 2),
                    "direction": direction
                })

                time_mod.sleep(0.05)

            except Exception:
                continue

        return jsonify({
            "status": "success",
            "count": len(results),
            "index_filter": index_filter,
            "results": results
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

def get_fyers_client():
    """Get authenticated Fyers client"""
    if 'access_token' not in session:
        raise Exception('No access token in session')
    
    return fyersModel.FyersModel(
        token=session['access_token'],
        is_async=False,
        client_id=session['client_id'],
        log_path=""
    )

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error='Page not found'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', error='Internal server error'), 500

if __name__ == '__main__':
    # Create directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=3000)
