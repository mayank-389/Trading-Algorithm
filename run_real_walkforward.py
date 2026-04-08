import json
from copy import deepcopy
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import yfinance as yf

from balanced_signal_generator import BalancedSignalGenerator


SYMBOLS = [
    "RELIANCE",
    "TCS",
    "INFY",
    "ICICIBANK",
]

# Costs/slippage for realistic paper-trading estimate (round-trip)
BROKERAGE_BPS = 8.0
CHARGES_BPS = 8.0
SLIPPAGE_BPS = 12.0
ROUND_TRIP_BPS = BROKERAGE_BPS + CHARGES_BPS + SLIPPAGE_BPS


def normalize_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or len(df) == 0:
        return pd.DataFrame()

    data = df.copy()
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [c[0] for c in data.columns]

    cols_map = {str(c).lower(): c for c in data.columns}
    required = ["open", "high", "low", "close", "volume"]
    if not all(k in cols_map for k in required):
        return pd.DataFrame()

    out = data[[cols_map["open"], cols_map["high"], cols_map["low"], cols_map["close"], cols_map["volume"]]].copy()
    out.columns = ["Open", "High", "Low", "Close", "Volume"]
    out = out.dropna()
    return out


def fetch_real_data(symbol: str, years: int = 10, interval: str = "1d") -> pd.DataFrame:
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * years)
    ticker = f"{symbol}.NS"
    df = yf.download(
        ticker,
        start=start_date,
        end=end_date,
        interval=interval,
        auto_adjust=False,
        progress=False,
        threads=False,
    )
    return normalize_ohlcv(df)


def apply_params(gen: BalancedSignalGenerator, params: dict) -> None:
    gen.min_confidence = params["min_confidence"]
    gen.base_atr_stop_mult = params["base_atr_stop_mult"]
    gen.low_vol_atr_stop_mult = params["low_vol_atr_stop_mult"]
    gen.high_vol_atr_stop_mult = params["high_vol_atr_stop_mult"]


def simulate(df: pd.DataFrame, gen: BalancedSignalGenerator, horizon: int = 5, cost_bps: float = ROUND_TRIP_BPS) -> dict:
    trades = 0
    wins = 0
    losses = 0
    pnl_pct_total = 0.0
    gross_win = 0.0
    gross_loss = 0.0

    if len(df) < 120:
        return {
            "trades": 0,
            "win_rate": 0.0,
            "net_return_pct": 0.0,
            "avg_trade_pct": 0.0,
            "profit_factor": 0.0,
        }

    for i in range(80, len(df) - horizon):
        window = df.iloc[: i + 1]
        signal = gen.generate_signal(window)
        if signal.get("signal") != "BUY":
            continue

        entry = float(signal.get("entry_price", 0.0))
        target = float(signal.get("target", 0.0))
        stop = float(signal.get("stop_loss", 0.0))
        if entry <= 0 or target <= 0 or stop <= 0:
            continue

        future_high = float(df["High"].iloc[i + 1 : i + 1 + horizon].max())
        future_low = float(df["Low"].iloc[i + 1 : i + 1 + horizon].min())
        future_close = float(df["Close"].iloc[i + horizon])

        if future_high >= target:
            exit_price = target
        elif future_low <= stop:
            exit_price = stop
        else:
            exit_price = future_close

        gross_pct = ((exit_price - entry) / entry) * 100.0
        net_pct = gross_pct - (cost_bps / 100.0)

        trades += 1
        pnl_pct_total += net_pct
        if net_pct > 0:
            wins += 1
            gross_win += net_pct
        else:
            losses += 1
            gross_loss += abs(net_pct)

    win_rate = (wins / trades * 100.0) if trades else 0.0
    avg_trade = (pnl_pct_total / trades) if trades else 0.0
    profit_factor = (gross_win / gross_loss) if gross_loss > 0 else 0.0

    return {
        "trades": trades,
        "win_rate": round(win_rate, 2),
        "net_return_pct": round(pnl_pct_total, 2),
        "avg_trade_pct": round(avg_trade, 4),
        "profit_factor": round(profit_factor, 2),
    }


def walk_forward_optimize(df: pd.DataFrame, param_grid: list[dict]) -> dict:
    # 2-year train + 1-year test rolling windows (daily)
    train_len = 252 * 2
    test_len = 252
    start_idx = 0
    folds = []

    while start_idx + train_len + test_len <= len(df):
        train_df = df.iloc[start_idx : start_idx + train_len]
        test_df = df.iloc[start_idx + train_len : start_idx + train_len + test_len]

        best_params = None
        best_score = -1e9

        for p in param_grid:
            gen = BalancedSignalGenerator()
            apply_params(gen, p)
            train_res = simulate(train_df, gen, horizon=5, cost_bps=ROUND_TRIP_BPS)
            # Objective favors profitable and stable configurations.
            score = train_res["avg_trade_pct"] * 100 + train_res["profit_factor"] * 2 + train_res["win_rate"] * 0.05
            if train_res["trades"] < 40:
                score -= 20
            if score > best_score:
                best_score = score
                best_params = deepcopy(p)

        test_gen = BalancedSignalGenerator()
        apply_params(test_gen, best_params)
        test_res = simulate(test_df, test_gen, horizon=5, cost_bps=ROUND_TRIP_BPS)

        folds.append(
            {
                "train_start": str(train_df.index[0].date()),
                "train_end": str(train_df.index[-1].date()),
                "test_start": str(test_df.index[0].date()),
                "test_end": str(test_df.index[-1].date()),
                "best_params": best_params,
                "test": test_res,
            }
        )

        start_idx += test_len

    return {"folds": folds}


def aggregate_walk_forward(symbol_results: dict) -> dict:
    total_trades = 0
    weighted_wins = 0.0
    total_net = 0.0
    pfs = []

    for _, res in symbol_results.items():
        for f in res.get("folds", []):
            t = f["test"]["trades"]
            w = f["test"]["win_rate"]
            total_trades += t
            weighted_wins += (w / 100.0) * t
            total_net += f["test"]["net_return_pct"]
            if f["test"]["profit_factor"] > 0:
                pfs.append(f["test"]["profit_factor"])

    win_rate = (weighted_wins / total_trades * 100.0) if total_trades else 0.0
    return {
        "total_trades": int(total_trades),
        "weighted_win_rate": round(win_rate, 2),
        "total_net_return_pct": round(total_net, 2),
        "avg_profit_factor": round(float(np.mean(pfs)) if pfs else 0.0, 2),
    }


def intraday_proxy_test(symbols: list[str], optimized_params: dict) -> dict:
    # yfinance intraday history is limited; use recent 60d 15m as live proxy.
    stats = []
    for s in symbols:
        ticker = f"{s}.NS"
        try:
            df = yf.download(
                ticker,
                period="60d",
                interval="15m",
                auto_adjust=False,
                progress=False,
                threads=False,
            )
            data = normalize_ohlcv(df)
            if len(data) < 200:
                continue
            gen = BalancedSignalGenerator()
            apply_params(gen, optimized_params)
            r = simulate(data, gen, horizon=20, cost_bps=ROUND_TRIP_BPS)
            if r["trades"] > 0:
                r["symbol"] = s
                stats.append(r)
        except Exception:
            continue

    if not stats:
        return {
            "symbols_tested": 0,
            "win_rate": 0.0,
            "avg_trade_pct": 0.0,
            "avg_profit_factor": 0.0,
        }

    df = pd.DataFrame(stats)
    total_trades = int(df["trades"].sum())
    weighted_wr = (df["win_rate"] * df["trades"]).sum() / max(total_trades, 1)
    weighted_avg_trade = (df["avg_trade_pct"] * df["trades"]).sum() / max(total_trades, 1)

    return {
        "symbols_tested": int(len(df)),
        "total_trades": total_trades,
        "win_rate": round(float(weighted_wr), 2),
        "avg_trade_pct": round(float(weighted_avg_trade), 4),
        "avg_profit_factor": round(float(df["profit_factor"].mean()), 2),
    }


def choose_global_params(symbol_results: dict) -> dict:
    # Pick median of best params from all folds/symbols for robust deployment.
    vals = {"min_confidence": [], "base_atr_stop_mult": [], "low_vol_atr_stop_mult": [], "high_vol_atr_stop_mult": []}
    for _, res in symbol_results.items():
        for f in res.get("folds", []):
            p = f["best_params"]
            for k in vals:
                vals[k].append(p[k])

    if not vals["min_confidence"]:
        return {
            "min_confidence": 40,
            "base_atr_stop_mult": 1.4,
            "low_vol_atr_stop_mult": 1.2,
            "high_vol_atr_stop_mult": 1.8,
        }

    return {
        "min_confidence": int(np.median(vals["min_confidence"])),
        "base_atr_stop_mult": float(np.median(vals["base_atr_stop_mult"])),
        "low_vol_atr_stop_mult": float(np.median(vals["low_vol_atr_stop_mult"])),
        "high_vol_atr_stop_mult": float(np.median(vals["high_vol_atr_stop_mult"])),
    }


def main():
    print("=" * 100)
    print("STEP 1: REAL 10-YEAR DATA DOWNLOAD")
    print("=" * 100)

    real_data = {}
    for s in SYMBOLS:
        df = fetch_real_data(s, years=10, interval="1d")
        if len(df) >= 1200:
            real_data[s] = df
            print(f"{s:12} -> {len(df)} candles")
        else:
            print(f"{s:12} -> skipped ({len(df)} candles)")

    print("\n" + "=" * 100)
    print("STEP 2: WALK-FORWARD OPTIMIZATION")
    print("=" * 100)

    param_grid = []
    for c in [35, 40, 45]:
        for b in [1.2, 1.4]:
            for h in [1.8]:
                param_grid.append(
                    {
                        "min_confidence": c,
                        "base_atr_stop_mult": b,
                        "low_vol_atr_stop_mult": max(1.0, b - 0.2),
                        "high_vol_atr_stop_mult": h,
                    }
                )

    symbol_wf = {}
    for s, df in real_data.items():
        wf = walk_forward_optimize(df, param_grid)
        symbol_wf[s] = wf
        fold_count = len(wf["folds"])
        trades = sum(f["test"]["trades"] for f in wf["folds"])
        wr = (
            sum(f["test"]["win_rate"] * f["test"]["trades"] for f in wf["folds"]) / max(trades, 1)
            if fold_count
            else 0.0
        )
        print(f"{s:12} -> folds={fold_count}, trades={trades}, wr={wr:.2f}%")

    wf_summary = aggregate_walk_forward(symbol_wf)
    global_params = choose_global_params(symbol_wf)

    print("\nWalk-forward summary:")
    print(json.dumps(wf_summary, indent=2))
    print("Global params:")
    print(json.dumps(global_params, indent=2))

    print("\n" + "=" * 100)
    print("STEP 3: INTRADAY LIVE EXPECTATION (15m proxy + costs/slippage)")
    print("=" * 100)

    intraday_stats = intraday_proxy_test(list(real_data.keys())[:12], global_params)
    print(json.dumps(intraday_stats, indent=2))

    output = {
        "generated_at": datetime.now().isoformat(),
        "cost_model_bps_round_trip": ROUND_TRIP_BPS,
        "symbols_with_real_10y_data": list(real_data.keys()),
        "walk_forward_summary": wf_summary,
        "optimized_global_params": global_params,
        "intraday_proxy": intraday_stats,
    }

    with open("walkforward_real_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print("\nSaved: walkforward_real_results.json")


if __name__ == "__main__":
    main()
