"""
Main trading system orchestrator.
Coordinates screener, news, chart analysis, trend detection, and combo broker.
"""

import logging

from chart_analyzer import ChartAnalyzer
from combo_broker import ComboBrokerConnector
from config import MARKET_CLOSE, MARKET_OPEN, NEWS_UPDATE_INTERVAL
from news_monitor import NewsMonitor
from stock_screener import AIStockScreener
from trend_detector import TrendDetector

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


try:
    broker = ComboBrokerConnector()
    broker_available = broker.connect()
except Exception as e:
    logger.warning("Broker combo not available: %s. Running in analysis mode.", e)
    broker = None
    broker_available = False


class TradingSystem:
    def __init__(self) -> None:
        self.screener = AIStockScreener()
        self.news_monitor = NewsMonitor()
        self.chart_analyzer = ChartAnalyzer()
        self.trend_detector = TrendDetector()
        self.broker = broker
        self.broker_available = broker_available
        self.active_positions = []
        self.daily_trades = []
        self.pnl = 0

        if not broker_available:
            logger.warning("Running in ANALYSIS MODE (broker not connected).")

    def morning_scan(self):
        """Run full morning scan at market open."""
        logger.info("RUNNING MORNING SCAN...")

        logger.info("Fetching market pulse...")
        market_pulse = self.news_monitor.get_market_pulse()
        print("\n" + "=" * 70)
        print("MARKET PULSE")
        print("=" * 70)
        print(market_pulse)

        logger.info("Screening stocks with AI...")
        screen_result = self.screener.run_full_screen()
        if screen_result:
            print("\n" + "=" * 70)
            print("STOCK SCREENING RESULTS")
            print("=" * 70)
            print(screen_result["recommendations"])

        logger.info("Analyzing sector trends...")
        sector_trends = self.news_monitor.monitor_sector_trends()
        print("\n" + "=" * 70)
        print("SECTOR TRENDS")
        print("=" * 70)
        for sector, data in sector_trends.items():
            print(f"{sector}: {data}")

        logger.info("Generating trading plan...")
        morning_data = f"""
Market Pulse:
{market_pulse}

Stock Recommendations:
{screen_result['recommendations'] if screen_result else 'No recommendations'}

Sector Status:
{str(sector_trends)}
"""
        trading_plan = self.trend_detector.generate_trading_plan(morning_data)
        print("\n" + "=" * 70)
        print("TODAY'S TRADING PLAN")
        print("=" * 70)
        print(trading_plan)

        return {
            "market_pulse": market_pulse,
            "screen_result": screen_result,
            "sector_trends": sector_trends,
            "trading_plan": trading_plan,
        }

    def analyze_stock(self, symbol: str):
        """Full analysis for a stock."""
        logger.info("Analyzing %s...", symbol)

        try:
            chart_result = self.chart_analyzer.full_analysis(symbol)
            news_watch = self.news_monitor.watch_stock(symbol.replace(".NS", ""))

            if chart_result and news_watch:
                correlation = self.trend_detector.correlate_signals(
                    symbol,
                    str(chart_result["patterns"]),
                    news_watch["sentiment"],
                    "Market uptrend",
                )

                print("\n" + "=" * 70)
                print(f"DETAILED ANALYSIS: {symbol}")
                print("=" * 70)
                print(f"\nPrice: Rs.{chart_result['current_price']:.2f}")
                print("\nTechnical Patterns:")
                for p in chart_result["patterns"]:
                    print(f"  {p}")
                print("\nNews Sentiment:")
                print(news_watch["sentiment"])
                print("\nCorrelated Signal:")
                print(correlation)

                return {
                    "symbol": symbol,
                    "chart": chart_result,
                    "news": news_watch,
                    "correlation": correlation,
                }
        except Exception as e:
            logger.error("Analysis failed for %s: %s", symbol, e)

        return None

    def check_broker_status(self) -> bool:
        """Check Upstox + Zerodha combo status."""
        logger.info("Checking broker combo connection...")
        if not self.broker:
            print("No broker connector loaded.")
            return False
        try:
            self.broker.connect()
            status = self.broker.get_status()
            print("\nBROKER STATUS")
            print("-" * 40)
            print(f"Upstox : {'Connected' if status['upstox'] else 'Disconnected'}")
            print(f"Zerodha: {'Connected' if status['zerodha'] else 'Disconnected'}")

            if status["any"]:
                profile = self.broker.get_account_details()
                if profile:
                    email = profile.get("email") or profile.get("user_email") or profile.get("user_name")
                    if email:
                        print(f"Account: {email}")
                return True

            print("No broker connected. Login URLs:")
            urls = self.broker.get_login_urls()
            print(f"Upstox : {urls.get('upstox')}")
            print(f"Zerodha: {urls.get('zerodha')}")
            return False
        except Exception as e:
            logger.error("Broker check failed: %s", e)
            return False

    def _extract_last_price(self, symbol: str, quote: dict):
        if symbol in quote and isinstance(quote[symbol], dict):
            return quote[symbol].get("last_price")
        for _, value in quote.items():
            if isinstance(value, dict) and value.get("last_price") is not None:
                return value.get("last_price")
        return None

    def _quote_candidates(self, symbol: str):
        base = symbol.replace(".NS", "").replace("NSE:", "").upper()
        return [symbol, base, f"NSE:{base}", f"{base}.NS"]

    def place_trade(self, symbol: str, action: str, quantity: int, target_price: float) -> bool:
        """Place trade using combo broker routing."""
        try:
            if not self.broker:
                logger.warning("Broker connector unavailable")
                return False

            if not self.broker.get_status().get("any"):
                self.broker.connect()
                if not self.broker.get_status().get("any"):
                    logger.warning("No broker connected")
                    return False

            logger.info("Placing %s order for %s...", action, symbol)

            quote = None
            quote_key = None
            for candidate in self._quote_candidates(symbol):
                quote = self.broker.get_quote(candidate)
                if quote:
                    quote_key = candidate
                    break
            if not quote:
                logger.error("Could not fetch quote for any candidate symbol format")
                return False

            current_price = self._extract_last_price(quote_key or symbol, quote)
            if current_price is None:
                logger.error("No last_price found in quote payload")
                return False

            clean_symbol = symbol.replace(".NS", "").replace("NSE:", "").upper()

            order_id = self.broker.place_order(
                symbol=clean_symbol,
                quantity=quantity,
                price=float(current_price),
                order_type="MARKET",
                side=action,
            )

            if order_id:
                self.active_positions.append(
                    {
                        "symbol": clean_symbol,
                        "action": action,
                        "quantity": quantity,
                        "entry": float(current_price),
                        "target": target_price,
                        "stoploss": float(current_price) * 0.98,
                        "order_id": order_id,
                    }
                )
                logger.info("Trade placed: %s", order_id)
                return True

        except Exception as e:
            logger.error("Trade placement failed: %s", e)

        return False

    def live_monitoring(self) -> None:
        """Monitor active positions."""
        if not self.active_positions:
            logger.info("No active positions")
            return

        logger.info("Monitoring %s positions...", len(self.active_positions))
        monitoring_summary = self.trend_detector.monitor_live(self.active_positions)
        print("\n" + "=" * 70)
        print("LIVE POSITION MONITORING")
        print("=" * 70)
        print(monitoring_summary)

    def end_of_day(self) -> None:
        """End of day analysis."""
        logger.info("Running end-of-day analysis...")

        if self.active_positions:
            logger.warning("Manual position closure required")

        review = self.trend_detector.end_of_day_review(self.daily_trades, self.pnl, "Market closed strong")

        print("\n" + "=" * 70)
        print("END OF DAY REVIEW")
        print("=" * 70)
        print(review)

    def run_continuous(self) -> None:
        """Run the trading system continuously."""
        logger.info("STARTING TRADING SYSTEM...")

        self.morning_scan()

        print("\n" + "=" * 70)
        print("READY FOR TRADING")
        print("=" * 70)
        print("\nOptions:")
        print("1. Analyze specific stock (e.g., 'analyze RELIANCE')")
        print("2. Check broker combo status ('broker' or 'zerodha')")
        print("3. Place trade ('trade RELIANCE BUY 1 2800')")
        print("4. Monitor positions ('monitor')")
        print("5. End of day ('eod')")
        print("6. Exit ('exit')")
        print("\nType 'help' for more commands")

        while True:
            try:
                cmd = input("\nEnter command: ").strip().lower()

                if cmd == "exit":
                    logger.info("Closing system...")
                    break
                if cmd == "help":
                    print("\nAvailable commands:")
                    print("  analyze [SYMBOL]    - Full analysis of a stock")
                    print("  broker              - Check Upstox + Zerodha combo connection")
                    print("  zerodha             - Alias of broker status (backward compatible)")
                    print("  monitor             - Monitor active positions")
                    print("  eod                 - End of day review")
                    print("  screen              - Run stock screener")
                    print("  news [SYMBOL]       - Check news for stock")
                    continue

                if cmd.startswith("analyze"):
                    symbol = cmd.split()[1].upper() if len(cmd.split()) > 1 else "RELIANCE"
                    self.analyze_stock(symbol + ".NS")
                elif cmd in {"broker", "zerodha"}:
                    self.check_broker_status()
                elif cmd.startswith("trade"):
                    parts = cmd.split()
                    if len(parts) >= 5:
                        sym = parts[1].upper()
                        action = parts[2].upper()
                        qty = int(parts[3])
                        target = float(parts[4])
                        # Keep .NS suffix behavior from existing project.
                        self.place_trade(sym, action, qty, target)
                    else:
                        print("Usage: trade SYMBOL BUY/SELL QTY TARGET")
                elif cmd == "monitor":
                    self.live_monitoring()
                elif cmd == "eod":
                    self.end_of_day()
                elif cmd == "screen":
                    self.morning_scan()
                elif cmd.startswith("news"):
                    symbol = cmd.split()[1].upper() if len(cmd.split()) > 1 else "RELIANCE"
                    news = self.news_monitor.watch_stock(symbol)
                    if news:
                        print(f"\nNews for {symbol}:")
                        print(news["sentiment"])
                else:
                    print("Unknown command. Type 'help' for options.")

            except KeyboardInterrupt:
                logger.info("Interrupted by user")
                break
            except Exception as e:
                logger.error("Command error: %s", e)


def main() -> None:
    """Main entry point."""
    try:
        _ = MARKET_OPEN, MARKET_CLOSE, NEWS_UPDATE_INTERVAL  # preserve current config import contract
        system = TradingSystem()
        system.run_continuous()
    except Exception as e:
        logger.error("Fatal error: %s", e)


if __name__ == "__main__":
    main()
