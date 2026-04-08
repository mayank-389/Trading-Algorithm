"""
PROFESSIONAL TRADING DASHBOARD
Web-based UI for AI Trading System
Flask + Plotly for real-time charts and analysis
"""

from flask import Flask, render_template, jsonify, request
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

from combo_broker import ComboBrokerConnector
from institutional_algo import InstitutionalAlgorithm
from chart_analyzer import ChartAnalyzer
from live_news import LiveNewsMonitor
from signal_generator import SignalGenerator
from balanced_signal_generator import BalancedSignalGenerator
from backtest import BacktestEngine, NIFTY_50, NIFTY_100_EXTRA, TECH_STOCKS, PHARMA_STOCKS, AUTO_STOCKS, FINANCE_STOCKS, ALL_STOCKS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Initialize trading components
broker = ComboBrokerConnector()
algo = InstitutionalAlgorithm()
chart_analyzer = ChartAnalyzer()
news_monitor = LiveNewsMonitor()
signal_generator = SignalGenerator()
balanced_signal_gen = BalancedSignalGenerator()  # NEW: Balanced approach generator

# Trading state
trading_state = {
    'positions': [],
    'cash': 100000,
    'equity': 100000,
    'paper_mode': True,
    'upstox_connected': False,
    'zerodha_connected': False,
    'last_scan': None,
    'signals': []
}

NIFTY_50 = ['RELIANCE', 'TCS', 'INFY', 'HDFC', 'ICICIBANK', 
            'HCLTECH', 'WIPRO', 'ASIANPAINT', 'MARUTI', 'LT']


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/status')
def get_status():
    """Get system status"""
    return jsonify({
        'paper_mode': trading_state['paper_mode'],
        'upstox': trading_state['upstox_connected'],
        'zerodha': trading_state['zerodha_connected'],
        'cash': trading_state['cash'],
        'equity': trading_state['equity'],
        'positions_count': len(trading_state['positions']),
        'last_scan': trading_state['last_scan']
    })


@app.route('/api/scan-stocks')
def scan_stocks():
    """Scan Nifty 50 for trading signals using parallel processing"""
    try:
        # Check if market is open (9:15 AM - 3:30 PM, Mon-Fri)
        from datetime import datetime
        now = datetime.now()
        weekday = now.weekday()  # 0-4 = Mon-Fri, 5-6 = Sat-Sun
        market_open = now.time() >= datetime.strptime("09:15", "%H:%M").time()
        market_close = now.time() <= datetime.strptime("15:30", "%H:%M").time()
        
        is_market_open = (0 <= weekday <= 4) and market_open and market_close
        
        signals = []
        start_time = datetime.now()
        
        def process_stock(symbol):
            """Process a single stock in parallel"""
            try:
                logger.info(f"Scanning {symbol}...")
                
                # Get data
                df = broker.fetch_data(symbol)
                if df is None or len(df) < 50:
                    return None
                
                # Generate signal using BALANCED approach
                signal = balanced_signal_gen.generate_signal(df)
                
                if signal.get('signal') == 'BUY' and signal.get('confidence', 0) >= 40:
                    return {
                        'symbol': symbol,
                        'signal_type': signal.get('signal', 'HOLD'),
                        'entry': float(signal.get('entry_price', 0)),
                        'target': float(signal.get('target', 0)),
                        'stop_loss': float(signal.get('stop_loss', 0)),
                        'confidence': float(signal.get('confidence', 0)),
                        'risk_reward': float(signal.get('risk_reward_ratio', 0)),
                        'entry_reason': signal.get('entry_reason', 'Balanced signal'),
                        'method': 'BALANCED'
                    }
            except Exception as e:
                logger.error(f"Error processing {symbol}: {e}")
            
            return None
        
        # **PARALLEL SCANNING** - Process 5 stocks simultaneously
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = {executor.submit(process_stock, symbol): symbol for symbol in NIFTY_50}
            
            for future in as_completed(futures):
                result = future.result()
                if result:
                    signals.append(result)
        
        scan_time = (datetime.now() - start_time).total_seconds()
        trading_state['signals'] = signals
        trading_state['last_scan'] = datetime.now().isoformat()
        
        logger.info(f"✅ Scan completed in {scan_time:.2f}s with {len(signals)} signals")
        
        return jsonify({
            'success': True,
            'signals': signals,
            'count': len(signals),
            'scan_time': f"{scan_time:.2f}s",
            'timestamp': trading_state['last_scan']
        })
    
    except Exception as e:
        logger.error(f"Scan error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/stock/<symbol>')
def get_stock_data(symbol):
    """Get stock data and analysis"""
    try:
        df = broker.fetch_data(symbol)
        if df is None:
            return jsonify({'error': 'Unable to fetch data'}), 400
        
        current_price = float(df['Close'].iloc[-1])
        change = ((df['Close'].iloc[-1] - df['Close'].iloc[-20]) / df['Close'].iloc[-20] * 100)
        
        # Generate signal using BALANCED approach
        signal = balanced_signal_gen.generate_signal(df)
        
        return jsonify({
            'symbol': symbol,
            'price': current_price,
            'change': change,
            'volume': int(df['Volume'].iloc[-1]),
            'signal': signal.get('signal', 'HOLD'),
            'confidence': float(signal.get('confidence', 0)),
            'entry': float(signal.get('entry_price', 0)),
            'target': float(signal.get('target', 0)),
            'stop_loss': float(signal.get('stop_loss', 0)),
            'risk_reward': float(signal.get('risk_reward_ratio', 0)),
            'entry_reason': signal.get('entry_reason', 'Balanced signal'),
            'method': 'BALANCED'
        })
    
    except Exception as e:
        logger.error(f"Error fetching {symbol}: {e}")
        return jsonify({'error': str(e)}), 400


@app.route('/api/chart/<symbol>')
def get_chart_data(symbol):
    """Get chart data for stock"""
    try:
        df = broker.fetch_data(symbol, days=7)
        
        if df is None or len(df) == 0:
            return jsonify({'error': 'No data'}), 400
        
        # Prepare chart data
        chart_data = {
            'dates': df.index.astype(str).tolist(),
            'open': df['Open'].tolist(),
            'high': df['High'].tolist(),
            'low': df['Low'].tolist(),
            'close': df['Close'].tolist(),
            'volume': df['Volume'].tolist()
        }
        
        return jsonify(chart_data)
    
    except Exception as e:
        logger.error(f"Chart error: {e}")
        return jsonify({'error': str(e)}), 400


@app.route('/api/positions')
def get_positions():
    """Get open positions"""
    return jsonify({
        'positions': trading_state['positions'],
        'cash': trading_state['cash'],
        'equity': trading_state['equity']
    })


@app.route('/api/position/open', methods=['POST'])
def open_position():
    """Open a new position"""
    try:
        data = request.json
        symbol = data.get('symbol')
        qty = int(data.get('quantity', 1))
        entry = float(data.get('entry', 0))
        target = float(data.get('target', 0))
        stop_loss = float(data.get('stop_loss', 0))
        
        # Paper trading - just record it
        position = {
            'id': len(trading_state['positions']) + 1,
            'symbol': symbol,
            'qty': qty,
            'entry': entry,
            'target': target,
            'stop_loss': stop_loss,
            'opened_at': datetime.now().isoformat(),
            'status': 'OPEN'
        }
        
        trading_state['positions'].append(position)
        trading_state['cash'] -= (entry * qty)
        
        logger.info(f"Position opened: {symbol} x{qty} @ ₹{entry}")
        
        return jsonify({
            'success': True,
            'position': position,
            'message': f'Position opened: {symbol} {qty} shares @ ₹{entry}'
        })
    
    except Exception as e:
        logger.error(f"Position error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/position/<int:position_id>/close', methods=['POST'])
def close_position(position_id):
    """Close a position"""
    try:
        pos = next((p for p in trading_state['positions'] if p['id'] == position_id), None)
        if not pos:
            return jsonify({'error': 'Position not found'}), 404
        
        exit_price = float(request.json.get('exit_price', pos['target']))
        
        # Calculate P&L
        pnl = (exit_price - pos['entry']) * pos['qty']
        
        pos['status'] = 'CLOSED'
        pos['closed_at'] = datetime.now().isoformat()
        pos['exit_price'] = exit_price
        pos['pnl'] = pnl
        
        trading_state['cash'] += (exit_price * pos['qty'])
        
        logger.info(f"Position closed: {pos['symbol']} | P&L: ₹{pnl}")
        
        return jsonify({
            'success': True,
            'position': pos,
            'pnl': pnl,
            'message': f"Closed {pos['symbol']}: P&L ₹{pnl:.2f}"
        })
    
    except Exception as e:
        logger.error(f"Close error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/news')
def get_news():
    """Get live market news"""
    try:
        report = news_monitor.analyze_live_news()
        return jsonify({
            'report': report,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/top10')
def get_top10():
    """Get top 10 screened stocks"""
    signals = sorted(
        trading_state['signals'],
        key=lambda x: x.get('confidence', 0),
        reverse=True
    )[:10]
    
    return jsonify({
        'stocks': signals,
        'count': len(signals)
    })


@app.route('/api/connect-zerodha', methods=['POST'])
def connect_zerodha():
    """Connect to Zerodha"""
    try:
        trading_state['zerodha_connected'] = True
        return jsonify({'success': True, 'message': 'Zerodha connected'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/connect-upstox', methods=['POST'])
def connect_upstox():
    """Connect to Upstox"""
    try:
        trading_state['upstox_connected'] = True
        return jsonify({'success': True, 'message': 'Upstox connected'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/backtest', methods=['POST'])
def run_backtest():
    """Run advanced backtest on historical data with expanded datasets"""
    try:
        data = request.json
        days = int(data.get('days', 365))
        sector = data.get('sector', 'nifty50')
        
        # Select stocks based on sector
        sector_map = {
            'nifty50': NIFTY_50,
            'nifty100': NIFTY_50 + NIFTY_100_EXTRA[:25],
            'tech': TECH_STOCKS,
            'pharma': PHARMA_STOCKS,
            'auto': AUTO_STOCKS,
            'finance': FINANCE_STOCKS,
            'all': ALL_STOCKS
        }
        
        symbols = sector_map.get(sector.lower(), NIFTY_50)
        
        logger.info(f"Starting advanced backtest on {sector.upper()} ({len(symbols)} stocks) over {days} days...")
        
        backtest_engine = BacktestEngine()
        result = backtest_engine.backtest_portfolio(
            symbols=symbols, 
            days=days, 
            capital=100000
        )
        
        # Generate report
        report = backtest_engine.generate_report(result)
        
        logger.info(f"Backtest complete: {result['metrics']['total_trades']} trades, {result['metrics']['win_rate']}% win rate")
        
        return jsonify({
            'success': True,
            'metrics': result['metrics'],
            'symbol_results': result.get('symbol_results', {}),
            'trades': result['trades'][:50],  # Return last 50 trades
            'report': report,
            'message': f"Backtest complete on {sector.upper()}: {result['metrics']['total_trades']} trades analyzed"
        })
    
    except Exception as e:
        logger.error(f"Backtest error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 400


if __name__ == '__main__':
    logger.info("🚀 Starting Trading Dashboard on http://localhost:5000")
    logger.info("📊 Paper Mode: ON")
    logger.info("Open browser and go to: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
