"""
UNIFIED TRADING SYSTEM
3 Modes: TRAIN (learn from past data) → BACKTEST (test on past data) → TRADE (live with real-time)
"""

import subprocess
import sys
import os
from datetime import datetime
import json

class UnifiedTradingSystem:
    """
    Complete trading system with 3 modes:
    1. TRAIN - Learn optimal parameters from 2 years of historical data
    2. BACKTEST - Test strategy on historical data (90-180 days)
    3. TRADE - Live trading with real-time market data
    """
    
    def display_banner(self):
        """Display main menu banner"""
        print("\n" + "="*80)
        print("⚡ UNIFIED INTELLIGENT TRADING SYSTEM ⚡")
        print("="*80)
        print("\nThree-Stage Trading Pipeline:")
        print("  Stage 1: TRAIN    → Learn from 2+ years of past data")
        print("  Stage 2: BACKTEST → Validate on 90-day historical period")
        print("  Stage 3: TRADE    → Execute live trades with real-time data")
        print("\n" + "="*80)
        print("\nMODE SELECTION")
        print("="*80)
        print("\n  1. 📚 TRAIN MODEL")
        print("     - Learns from 2 years of historical data (50 stocks)")
        print("     - OR: 5 years, 10 years, custom period")
        print("     - Optimizes entry/exit parameters")
        print("     - Identifies best performing stocks")
        print("     - Time: 10-20 minutes (one-time)")
        print("     - Output: optimal_params.json")
        
        print("\n  2. 📊 BACKTEST STRATEGY")
        print("     - Tests trained model on 90 days of past data")
        print("     - Shows win rate, profit factor, max drawdown")
        print("     - Validates before live trading")
        print("     - Time: 2-5 minutes")
        print("     - Requirement: Must run TRAIN first")
        
        print("\n  3. 💹 LIVE TRADING")
        print("     - Real-time trading with current market data")
        print("     - Auto-scans 50 stocks every 5 minutes")
        print("     - Auto-executes trades with paper trading")
        print("     - Real-time monitoring and position management")
        print("     - Time: Continuous (60 min or until stopped)")
        print("     - Requirement: Must run BACKTEST first")
        
        print("\n" + "="*80)
        print("\nGETTING STARTED")
        print("="*80)
        print("\nRECOMMENDED WORKFLOW:")
        print("\n  First Time Setup:")
        print("    1. Select Option 1 (TRAIN) - Takes 10-20 minutes")
        print("    2. Wait for training to complete")
        print("    3. Check optimal_params.json")
        
        print("\n  Validation Phase:")
        print("    1. Select Option 2 (BACKTEST) - Takes 2-5 minutes")
        print("    2. Review win rate and profit factor")
        print("    3. If win_rate >= 70% → Ready for trading")
        
        print("\n  Trading Phase:")
        print("    1. Select Option 3 (TRADE) - Real-time trading")
        print("    2. Monitor portfolio in real-time")
        print("    3. System auto-scans, signals, exits trades")
        print("    4. Check final summary for P&L")
        
        print("\n" + "="*80)
    
    def show_current_status(self):
        """Show current system status"""
        print("\n" + "="*80)
        print("SYSTEM STATUS")
        print("="*80)
        
        # Check if model trained
        if os.path.exists('optimal_params.json'):
            try:
                with open('optimal_params.json', 'r') as f:
                    params = json.load(f)
                print(f"\n✅ Model Trained")
                print(f"   Date: {params.get('training_date', 'Unknown')}")
                print(f"   Average Accuracy: {params.get('average_accuracy', 'Unknown')}")
                print(f"   Recommended Stocks: {len(params.get('recommended_stocks', []))}")
            except:
                print("\n⚠️  optimal_params.json exists but cannot be read")
        else:
            print("\n❌ Model not trained yet")
            print("   Run Option 1 (TRAIN) first")
        
        print("\n" + "="*80)
    
    def run_train(self):
        """Run model training"""
        print("\n" + "="*80)
        print("STARTING MODEL TRAINING")
        print("="*80)
        print("\nThis will train the algorithm on historical data")
        print("Choose how much historical data to use:\n")
        print("  1. 2 Years   (730 days)   - Quick training, recent data")
        print("  2. 5 Years   (1,825 days) - Balanced approach")
        print("  3. 10 Years  (3,650 days) - Long-term patterns")
        print("  4. Custom    (your choice)")
        print("  5. Cancel")
        
        choice = input("\nSelect (1-5): ").strip()
        
        training_days = None
        if choice == '1':
            training_days = 730
            print("\nUsing 2 years of data (730 days)")
        elif choice == '2':
            training_days = 1825
            print("\nUsing 5 years of data (1,825 days)")
        elif choice == '3':
            training_days = 3650
            print("\nUsing 10 years of data (3,650 days)")
        elif choice == '4':
            try:
                days_input = input("Enter number of days (e.g., 730, 1825, 3650, 5000): ")
                training_days = int(days_input)
                print(f"\nUsing {training_days} days ({training_days/365:.1f} years) of data")
            except:
                print("Invalid input, using default: 1,825 days (5 years)")
                training_days = 1825
        elif choice == '5':
            print("Training cancelled")
            return
        else:
            print("Invalid choice, using default: 1,825 days (5 years)")
            training_days = 1825
        
        print(f"\nStocks: 50 quality Nifty stocks")
        print(f"Parallel Workers: 5")
        print(f"Duration: 5-20 minutes (depending on internet speed)")
        print("\nPress Enter to start training...")
        input()
        
        try:
            result = subprocess.run([sys.executable, 'model_trainer.py', str(training_days)], 
                                  capture_output=False)
            
            if result.returncode == 0:
                print("\n✅ Training completed successfully!")
                print("Next: Run BACKTEST to validate the model")
            else:
                print("\n❌ Training failed. Check error messages above.")
            
        except Exception as e:
            print(f"\n❌ Error running training: {e}")
    
    def run_backtest(self):
        """Run backtest"""
        print("\n" + "="*80)
        print("STARTING BACKTEST")
        print("="*80)
        
        if not os.path.exists('optimal_params.json'):
            print("\n❌ Model not trained yet!")
            print("Please run Option 1 (TRAIN) first")
            input("\nPress Enter to return to menu...")
            return
        
        print("\nThis will test the trained model on 90 days of past data")
        print("Shows: Win rate, profit factor, max drawdown, trades")
        print("Duration: 2-5 minutes")
        print("\nPress Enter to start backtest...")
        input()
        
        try:
            result = subprocess.run([sys.executable, 'run_backtest_nifty50.py'], 
                                  capture_output=False)
            
            if result.returncode == 0:
                print("\n✅ Backtest completed!")
                print("Next: Run LIVE TRADING to trade with real-time data")
            else:
                print("\n❌ Backtest failed. Check error messages above.")
            
        except Exception as e:
            print(f"\n❌ Error running backtest: {e}")
    
    def run_trading(self):
        """Run live trading"""
        print("\n" + "="*80)
        print("STARTING LIVE TRADING")
        print("="*80)
        
        print("\nLive Trading Mode - Real-time Paper Trading")
        print("=" * 80)
        print("\nWhat would you like to do?")
        print("\n  1. Run automated trading (60 minutes)")
        print("  2. Run with custom duration (enter minutes)")
        print("  3. Interactive mode (manual control)")
        print("  4. Back to main menu")
        
        choice = input("\nSelect (1-4): ").strip()
        
        if choice == '1':
            duration = 60
        elif choice == '2':
            try:
                duration = int(input("Enter duration in minutes (0=infinite): "))
            except:
                duration = 60
        elif choice == '3':
            duration = -1  # Signal for interactive mode
        elif choice == '4':
            return
        else:
            print("Invalid choice")
            return
        
        print("\nPress Enter to start trading...")
        input()
        
        try:
            cmd = [sys.executable, 'intelligent_auto_trader.py']
            if duration >= 0:
                cmd.append(str(duration))
            
            result = subprocess.run(cmd, capture_output=False)
            
            if result.returncode == 0:
                print("\n✅ Trading session completed!")
            else:
                print("\n❌ Trading session ended with error.")
            
        except Exception as e:
            print(f"\n❌ Error running trading: {e}")
    
    def run_menu(self):
        """Main interactive menu"""
        
        while True:
            self.display_banner()
            self.show_current_status()
            
            print("\nSELECT MODE:")
            print("  1. 📚 TRAIN MODEL (learn from 2 years of data)")
            print("  2. 📊 BACKTEST (validate on 90 days)")
            print("  3. 💹 LIVE TRADING (real-time with real data)")
            print("  4. 📈 VIEW PERFORMANCE HISTORY")
            print("  5. ⚙️  SETTINGS & CONFIGURATION")
            print("  6. ❌ EXIT")
            
            choice = input("\nSelect mode (1-6): ").strip()
            
            if choice == '1':
                self.run_train()
            elif choice == '2':
                self.run_backtest()
            elif choice == '3':
                self.run_trading()
            elif choice == '4':
                self.show_history()
            elif choice == '5':
                self.show_settings()
            elif choice == '6':
                print("\n👋 Thank you for using Unified Trading System!")
                break
            else:
                print("\n❌ Invalid choice. Please select 1-6")
            
            input("\nPress Enter to continue...")
    
    def show_history(self):
        """Show trading history and performance"""
        print("\n" + "="*80)
        print("PERFORMANCE HISTORY")
        print("="*80)
        
        if not os.path.exists('trade_log.csv'):
            print("\nNo trading history found yet.")
            print("Run Option 3 (LIVE TRADING) to generate history.")
            return
        
        try:
            import pandas as pd
            df = pd.read_csv('trade_log.csv')
            
            print(f"\nTotal Trades: {len(df)}")
            
            if 'PnL' in df.columns:
                wins = (df['PnL'] > 0).sum()
                losses = (df['PnL'] < 0).sum()
                total_pnl = df['PnL'].sum()
                
                print(f"Wins: {wins} | Losses: {losses} | Neutral: {len(df) - wins - losses}")
                print(f"Win Rate: {wins/len(df)*100:.1f}%")
                print(f"Total P&L: Rs {total_pnl:,.0f}")
                
                if len(df) > 0:
                    print(f"\nLast 5 Trades:")
                    print(df[['Symbol', 'EntryPrice', 'ExitPrice', 'PnL']].tail(5).to_string(index=False))
        except Exception as e:
            print(f"Error reading history: {e}")
    
    def show_settings(self):
        """Show settings and configuration"""
        print("\n" + "="*80)
        print("SETTINGS & CONFIGURATION")
        print("="*80)
        
        print("\nTrading Parameters:")
        print("  - Initial Capital: Rs 100,000")
        print("  - Stop Loss: 2-3% per trade")
        print("  - Risk/Reward: 3:1 minimum")
        print("  - Position Size: Risk-adjusted (2-3% risk per trade)")
        print("  - Max Active Trades: 5 concurrent positions")
        print("  - Holding Period: 2-5 days typical")
        
        print("\nData Parameters:")
        print("  - Training Data: 2 years (730 days)")
        print("  - Backtest Period: 90 days")
        print("  - Live Scan Interval: 5 minutes")
        print("  - Min Confidence: 75%+")
        
        print("\nStock Universe:")
        print("  - Live Trading: Top 50 Nifty stocks")
        print("  - Training: 50 quality stocks")
        print("  - Backtest: Subset of trained stocks")
        
        print("\nAccuracy Targets:")
        print("  - Target Win Rate: 70%+")
        print("  - Target Profit Factor: 1.5+")
        print("  - Min Avg Trade: +Rs 100")
        
        print("\nFiles Generated:")
        print("  - optimal_params.json - Trained parameters")
        print("  - trade_log.csv - Trade history")
        print("  - backtest_results.json - Backtest metrics")


def main():
    """Main entry point"""
    system = UnifiedTradingSystem()
    
    try:
        system.run_menu()
    except KeyboardInterrupt:
        print("\n\n👋 System interrupted by user")
    except Exception as e:
        print(f"\n❌ System error: {e}")


if __name__ == '__main__':
    main()
