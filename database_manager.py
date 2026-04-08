"""
PROFESSIONAL DATABASE MANAGER
Store and manage real-time market data from Upstox

Features:
- SQLite database for persistent storage
- Real-time OHLCV data updates
- Automatic data synchronization
- Query historical data for analysis
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import os

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manage SQLite database for market data storage"""
    
    def __init__(self, db_path='market_data.db'):
        """Initialize database connection"""
        self.db_path = db_path
        self.conn = None
        self.init_database()
    
    def init_database(self):
        """Create database tables if they don't exist"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            cursor = self.conn.cursor()
            
            # Create OHLCV data table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS market_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    timestamp DATETIME NOT NULL,
                    open REAL NOT NULL,
                    high REAL NOT NULL,
                    low REAL NOT NULL,
                    close REAL NOT NULL,
                    volume INTEGER NOT NULL,
                    interval TEXT DEFAULT '1d',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(symbol, timestamp, interval)
                )
            ''')
            
            # Create indices for fast queries
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_symbol ON market_data(symbol)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON market_data(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_symbol_timestamp ON market_data(symbol, timestamp)')
            
            # Create signal history table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS signals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    signal_type TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    entry_price REAL NOT NULL,
                    stop_loss REAL NOT NULL,
                    target_price REAL NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'PENDING'
                )
            ''')
            
            # Create trades table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    entry_date DATETIME NOT NULL,
                    exit_date DATETIME,
                    entry_price REAL NOT NULL,
                    exit_price REAL,
                    quantity INTEGER NOT NULL,
                    pnl REAL,
                    status TEXT DEFAULT 'OPEN',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            self.conn.commit()
            logger.info("✅ Database initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Database initialization error: {e}")
            raise
    
    def insert_ohlcv(self, symbol, timestamp, open_price, high, low, close, volume, interval='1d'):
        """Insert OHLCV data into database"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO market_data 
                (symbol, timestamp, open, high, low, close, volume, interval)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (symbol, timestamp, open_price, high, low, close, volume, interval))
            self.conn.commit()
            logger.debug(f"Inserted data for {symbol} @ {timestamp}")
            
        except Exception as e:
            logger.error(f"Error inserting OHLCV data: {e}")
            self.conn.rollback()
    
    def insert_batch_ohlcv(self, df, symbol, interval='1d'):
        """Insert batch of OHLCV data (pandas DataFrame)"""
        try:
            cursor = self.conn.cursor()
            
            for idx, row in df.iterrows():
                timestamp = idx if isinstance(idx, str) else idx.isoformat()
                cursor.execute('''
                    INSERT OR REPLACE INTO market_data 
                    (symbol, timestamp, open, high, low, close, volume, interval)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    symbol,
                    timestamp,
                    float(row['Open']),
                    float(row['High']),
                    float(row['Low']),
                    float(row['Close']),
                    int(row['Volume']),
                    interval
                ))
            
            self.conn.commit()
            logger.info(f"✅ Inserted {len(df)} records for {symbol}")
            
        except Exception as e:
            logger.error(f"Error inserting batch data: {e}")
            self.conn.rollback()
    
    def get_ohlcv(self, symbol, days=90, interval='1d'):
        """Fetch OHLCV data for a symbol from database"""
        try:
            query = '''
                SELECT timestamp, open, high, low, close, volume
                FROM market_data
                WHERE symbol = ? AND interval = ?
                AND timestamp >= datetime('now', ?)
                ORDER BY timestamp ASC
            '''
            
            df = pd.read_sql_query(
                query,
                self.conn,
                params=(symbol, interval, f'-{days} days'),
                parse_dates=['timestamp'],
                index_col='timestamp'
            )
            
            if df.empty:
                logger.warning(f"No data found for {symbol}")
                return None
            
            logger.info(f"✅ Retrieved {len(df)} candles for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching OHLCV data: {e}")
            return None
    
    def get_latest_price(self, symbol):
        """Get the latest price for a symbol"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT close, timestamp
                FROM market_data
                WHERE symbol = ?
                ORDER BY timestamp DESC
                LIMIT 1
            ''', (symbol,))
            
            result = cursor.fetchone()
            if result:
                return {'price': result[0], 'timestamp': result[1]}
            return None
            
        except Exception as e:
            logger.error(f"Error fetching latest price: {e}")
            return None
    
    def insert_signal(self, symbol, signal_type, confidence, entry_price, stop_loss, target_price):
        """Record a generated trading signal"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO signals 
                (symbol, signal_type, confidence, entry_price, stop_loss, target_price)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (symbol, signal_type, confidence, entry_price, stop_loss, target_price))
            self.conn.commit()
            logger.info(f"Signal recorded: {symbol} - {signal_type} @ ₹{entry_price}")
            
        except Exception as e:
            logger.error(f"Error recording signal: {e}")
            self.conn.rollback()
    
    def insert_trade(self, symbol, entry_date, entry_price, quantity):
        """Record a trade execution"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO trades 
                (symbol, entry_date, entry_price, quantity, status)
                VALUES (?, ?, ?, ?, 'OPEN')
            ''', (symbol, entry_date, entry_price, quantity))
            self.conn.commit()
            trade_id = cursor.lastrowid
            logger.info(f"Trade opened: {symbol} - {quantity} @ ₹{entry_price}")
            return trade_id
            
        except Exception as e:
            logger.error(f"Error recording trade: {e}")
            self.conn.rollback()
            return None
    
    def close_trade(self, trade_id, exit_date, exit_price):
        """Close an open trade"""
        try:
            cursor = self.conn.cursor()
            
            # Fetch entry price and quantity
            cursor.execute('''
                SELECT entry_price, quantity FROM trades WHERE id = ?
            ''', (trade_id,))
            
            result = cursor.fetchone()
            if not result:
                logger.warning(f"Trade {trade_id} not found")
                return
            
            entry_price, quantity = result
            pnl = (exit_price - entry_price) * quantity
            
            # Update trade
            cursor.execute('''
                UPDATE trades 
                SET exit_date = ?, exit_price = ?, pnl = ?, status = 'CLOSED'
                WHERE id = ?
            ''', (exit_date, exit_price, pnl, trade_id))
            
            self.conn.commit()
            logger.info(f"Trade closed: ID {trade_id} - PnL: ₹{pnl:.2f}")
            
        except Exception as e:
            logger.error(f"Error closing trade: {e}")
            self.conn.rollback()
    
    def get_all_symbols(self):
        """Get list of all tracked symbols"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT DISTINCT symbol FROM market_data')
            symbols = [row[0] for row in cursor.fetchall()]
            return symbols
            
        except Exception as e:
            logger.error(f"Error fetching symbols: {e}")
            return []
    
    def get_database_stats(self):
        """Get database statistics"""
        try:
            cursor = self.conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM market_data')
            total_records = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(DISTINCT symbol) FROM market_data')
            total_symbols = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM trades WHERE status = "OPEN"')
            open_trades = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM signals WHERE status = "PENDING"')
            pending_signals = cursor.fetchone()[0]
            
            return {
                'total_records': total_records,
                'total_symbols': total_symbols,
                'open_trades': open_trades,
                'pending_signals': pending_signals,
                'db_file': self.db_path,
                'db_size_mb': os.path.getsize(self.db_path) / (1024*1024)
            }
            
        except Exception as e:
            logger.error(f"Error fetching stats: {e}")
            return None
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")


if __name__ == '__main__':
    # Test the database
    db = DatabaseManager()
    
    # Insert test data
    now = datetime.now()
    for i in range(30):
        date = now - timedelta(days=i)
        db.insert_ohlcv(
            symbol='RELIANCE',
            timestamp=date.isoformat(),
            open_price=2500 + i,
            high=2510 + i,
            low=2490 + i,
            close=2505 + i,
            volume=1000000
        )
    
    # Retrieve data
    df = db.get_ohlcv('RELIANCE', days=90)
    print(f"\n✅ Stored and retrieved {len(df)} candles")
    print(df.head())
    
    # Print stats
    stats = db.get_database_stats()
    print(f"\n📊 Database Stats:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    db.close()
