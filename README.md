# 📈 Market Dashboard

A real-time stock market dashboard built with **Streamlit** and powered by the **[Polygon.io](https://polygon.io)** (Massive Market Data) API.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

| Page | Description |
|---|---|
| **Main Dashboard** | Real-time price, OHLCV metrics, candlestick / line / area charts, company info |
| **Market Movers** | Top gainers & losers across US equities |
| **Ticker Search** | Search any stock, ETF, or index by name or symbol |
| **Market Status** | Live open/closed status for exchanges & currency markets |

---

## 🚀 Deploy on Streamlit Community Cloud

1. **Fork or clone** this repo to your own GitHub account.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in.
3. Click **"New app"** → select your forked repo → set **Main file path** to `app.py`.
4. Click **Deploy**.
5. Paste your [Polygon.io](https://polygon.io) API key in the sidebar when the app loads.

> **Tip:** Store your API key as a Streamlit secret for a more secure setup:
> 1. In the Streamlit Cloud dashboard → **Settings → Secrets**
> 2. Add: `POLYGON_API_KEY = "your_key_here"`
> 3. In `app.py`, replace the text input with: `api_key = st.secrets["POLYGON_API_KEY"]`

---

## 💻 Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/market-dashboard.git
cd market-dashboard

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
streamlit run app.py
```

Then open http://localhost:8501 and enter your Polygon.io API key.

---

## 📁 Project Structure

```
market-dashboard/
├── app.py                    # Main dashboard page
├── pages/
│   ├── 1_Market_Movers.py    # Gainers & losers
│   ├── 2_Ticker_Search.py    # Ticker search
│   └── 3_Market_Status.py    # Exchange status
├── utils/
│   ├── api.py                # Polygon.io API client
│   ├── charts.py             # Plotly chart helpers
│   └── formatters.py         # Number/price formatters
├── .streamlit/
│   └── config.toml           # Streamlit dark theme config
├── requirements.txt
└── .gitignore
```

---

## 🔑 Getting a Free API Key

1. Go to [polygon.io](https://polygon.io)
2. Sign up for a free account
3. Copy your API key from the dashboard
4. Paste it into the app sidebar

> **Free tier limits:** 5 API calls per minute. Delayed data (15 min) on some endpoints.

---

## 📊 API Endpoints Used

| Feature | Endpoint |
|---|---|
| Real-time snapshot | `GET /v2/snapshot/locale/us/markets/stocks/tickers/{ticker}` |
| Company details | `GET /v3/reference/tickers/{ticker}` |
| Historical OHLCV | `GET /v2/aggs/ticker/{ticker}/range/{mult}/{span}/{from}/{to}` |
| Previous close | `GET /v2/aggs/ticker/{ticker}/prev` |
| Gainers / Losers | `GET /v2/snapshot/locale/us/markets/stocks/{direction}` |
| Market status | `GET /v1/marketstatus/now` |
| Ticker search | `GET /v3/reference/tickers?search={query}` |

---

## ⚠️ Disclaimer

This dashboard is for **informational purposes only** and does not constitute financial advice. All market data is provided by Polygon.io.

---

*Built with ❤️ using Streamlit + Plotly + Polygon.io*
