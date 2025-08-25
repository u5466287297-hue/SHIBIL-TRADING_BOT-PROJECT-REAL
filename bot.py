from flask import Flask, jsonify
import yfinance as yf
import pandas as pd
import ta

app = Flask(__name__)

def get_signals(symbol="EURUSD=X", interval="1m", period="1d"):
    try:
        df = yf.download(symbol, interval=interval, period=period)

        if df.empty:
            return {"signal": "NO DATA", "confidence": 0}

        # Индикатори
        df["RSI"] = ta.momentum.RSIIndicator(df["Close"]).rsi()
        df["MA"] = ta.trend.SMAIndicator(df["Close"], window=14).sma_indicator()
        df["ATR"] = ta.volatility.AverageTrueRange(
            df["High"], df["Low"], df["Close"], window=14
        ).average_true_range()

        last = df.iloc[-1]

        signal = "HOLD"
        confidence = 50

        if last["RSI"] < 30 and last["Close"] > last["MA"]:
            signal = "BUY"
            confidence = 80
        elif last["RSI"] > 70 and last["Close"] < last["MA"]:
            signal = "SELL"
            confidence = 80

        # ATR филтър (избягва фалшиви сигнали)
        if last["ATR"] < df["ATR"].mean() * 0.5:
            signal = "NO TRADE"
            confidence = 0

        return {"signal": signal, "confidence": confidence}

    except Exception as e:
        return {"error": str(e)}

@app.route("/")
def home():
    return "Trading Bot is running!"

@app.route("/signal")
def signal():
    return jsonify(get_signals())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
