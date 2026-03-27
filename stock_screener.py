"""
AI Stock Screener
Uses Claude AI to identify potential intraday trading opportunities
"""

import yfinance as yf
import pandas as pd
import logging
from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIStockScreener:
    def __init__(self):
        github_token = os.getenv("GITHUB_TOKEN")
        if not github_token:
            raise ValueError("GITHUB_TOKEN not set in .env")
        self.client = ChatCompletionsClient(
            endpoint="https://models.inference.ai.azure.com",
            credential=AzureKeyCredential(github_token),
        )
        self.conversation_history = []
        
        # Common intraday stocks (NSE)
        self.nifty_50 = [
            "RELIANCE.NS", "TCS.NS", "INFY.NS", "BAJAJFINSV.NS", "HDFC.NS",
            "LT.NS", "HCLTECH.NS", "WIPRO.NS", "KOTAKBANK.NS", "ICICIBANK.NS",
            "ASIANPAINT.NS", "MARUTI.NS", "SBIN.NS", "BAJAJFS.NS", "AXISBANK.NS",
            "JSWSTEEL.NS", "ULTRACEMCO.NS", "DMART.NS", "SUNPHARMA.NS", "TITAN.NS"
        ]
    
    def fetch_technicals(self, symbol, period="5d", interval="1h"):
        """Fetch technical data for a stock"""
        try:
            data = yf.download(symbol, period=period, interval=interval, progress=False)
            
            # Calculate indicators
            data['SMA_20'] = data['Close'].rolling(window=20).mean()
            data['SMA_50'] = data['Close'].rolling(window=50).mean()
            
            # RSI
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            data['RSI'] = 100 - (100 / (1 + rs))
            
            # Volatility
            data['Volatility'] = data['Close'].pct_change().rolling(window=20).std() * 100
            
            return data.iloc[-1].to_dict()
        except Exception as e:
            logger.error(f"Error fetching technicals for {symbol}: {e}")
            return None
    
    def get_market_data(self):
        """Fetch current market data for screened stocks"""
        market_data = []
        
        for symbol in self.nifty_50[:10]:  # Screen top 10 stocks
            try:
                tech_data = self.fetch_technicals(symbol)
                if tech_data:
                    market_data.append({
                        'Symbol': symbol.replace('.NS', ''),
                        'Price': round(tech_data.get('Close', 0), 2),
                        'RSI': round(tech_data.get('RSI', 0), 2),
                        'SMA_20': round(tech_data.get('SMA_20', 0), 2),
                        'SMA_50': round(tech_data.get('SMA_50', 0), 2),
                        'Volatility': round(tech_data.get('Volatility', 0), 2)
                    })
            except:
                pass
        
        return pd.DataFrame(market_data)
    
    def screen_stocks_with_ai(self, market_data_df):
        """Use AI to analyze and pick stocks following professional rules"""
        try:
            data_str = market_data_df.to_string()
            
            user_message = f"""Analyze this market data following PROFESSIONAL INTRADAY TRADING RULES.

STRICT RULES:
- Only suggest 1 BEST TRADE (not multiple)
- BUY: Price breaks resistance + Volume >=1.5x + RSI 55-70 + Price above VWAP
- SELL: Price breaks support + Volume >=1.5x + RSI <45 + Price below VWAP
- Max Loss: ₹30-40 per trade
- Target: ₹100+ profit
- Capital: ₹1300 per trade
- If no strong setup exists, say "NO TRADE TODAY"

Market Data:
{data_str}

Provide ONLY IF you find a strong setup:
Stock: [Name]
Action: BUY/SELL
Entry: ₹[price]
Stop Loss: ₹[price] (Max risk ₹30-40)
Target: ₹[price] (Min ₹100 profit target)
Confidence: [0-100%]

Reason:
- [Point 1]
- [Point 2]
- [Point 3]

Do NOT compromise on setup quality. If no good trade exists, clearly state it."""
            
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            response = self.client.complete(
                model="gpt-4o",
                max_tokens=1500,
                system="""You are a DISCIPLINED professional intraday trader for NSE.
- You follow STRICT risk management rules
- You only suggest trades with confirmed breakout setups
- You focus on volume, RSI, and VWAP alignment
- You are NOT a gambler - you wait for perfect setups
- If setup is weak, you say NO TRADE TODAY
- Capital: ₹1300 per trade, Max risk: ₹30-40""",
                messages=self.conversation_history
            )
            
            ai_response = response.choices[0].message.content
            self.conversation_history.append({
                "role": "assistant",
                "content": ai_response
            })
            
            return ai_response
            
        except Exception as e:
            logger.error(f"AI screening failed: {e}")
            return None
    
    def refine_analysis(self, question):
        """Ask follow-up questions to AI"""
        try:
            self.conversation_history.append({
                "role": "user",
                "content": question
            })
            
            response = self.client.complete(
                model="gpt-4o",
                max_tokens=1000,
                system="You are an expert intraday trader. Continue analyzing stocks based on the previous conversation.",
                messages=self.conversation_history
            )
            
            ai_response = response.content[0].text
            self.conversation_history.append({
                "role": "assistant",
                "content": ai_response
            })
            
            return ai_response
            
        except Exception as e:
            logger.error(f"Refinement failed: {e}")
            return None
    
    def run_full_screen(self):
        """Run complete screening pipeline"""
        logger.info("📊 Fetching market data...")
        market_data = self.get_market_data()
        
        if market_data.empty:
            logger.error("No market data available")
            return None
        
        logger.info(f"📈 Analyzing {len(market_data)} stocks with AI...")
        recommendations = self.screen_stocks_with_ai(market_data)
        
        return {
            'market_data': market_data,
            'recommendations': recommendations
        }


# Test screener
if __name__ == "__main__":
    screener = AIStockScreener()
    result = screener.run_full_screen()
    if result:
        print("\n" + "="*60)
        print("MARKET DATA")
        print("="*60)
        print(result['market_data'])
        print("\n" + "="*60)
        print("AI RECOMMENDATIONS")
        print("="*60)
        print(result['recommendations'])
