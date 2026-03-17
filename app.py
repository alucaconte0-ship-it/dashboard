import streamlit as st
from utils.api import PolygonClient
from utils.charts import (
    render_price_chart,
    render_volume_chart,
    render_returns_chart,
)
from utils.formatters import fmt_price, fmt_pct, fmt_large_num, color_metric
import pandas as pd
from datetime import datetime, timedelta

# ─── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Market Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Syne', sans-serif;
    }
    .mono { font-family: 'JetBrains Mono', monospace; }

    .stApp { background-color: #0a0e1a; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

    /* Sidebar */
    section[data-testid="stSidebar"] { background-color: #0d1220; border-right: 1px solid #1e2d4a; }
    section[data-testid="stSidebar"] .stTextInput input {
        background: #111827; border: 1px solid #1e2d4a; color: #e2e8f0;
        font-family: 'JetBrains Mono', monospace; border-radius: 6px;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #0f1929 0%, #111827 100%);
        border: 1px solid #1e2d4a;
        border-radius: 12px;
        padding: 20px 22px;
        margin-bottom: 12px;
    }
    .metric-label {
        font-size: 11px; text-transform: uppercase; letter-spacing: 2px;
        color: #4a6fa5; margin-bottom: 4px; font-weight: 700;
    }
    .metric-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 26px; font-weight: 600; color: #e2e8f0;
    }
    .metric-sub {
        font-family: 'JetBrains Mono', monospace;
        font-size: 13px; margin-top: 4px;
    }
    .positive { color: #10b981; }
    .negative { color: #ef4444; }
    .neutral  { color: #94a3b8; }

    /* Ticker header */
    .ticker-header { margin-bottom: 1.5rem; }
    .ticker-symbol {
        font-size: 48px; font-weight: 800; color: #f0f6ff;
        letter-spacing: -1px; line-height: 1;
    }
    .ticker-name { font-size: 16px; color: #4a6fa5; margin-top: 4px; }

    /* Tag badge */
    .badge {
        display: inline-block;
        background: #1a2540; border: 1px solid #2a3f6a;
        border-radius: 20px; padding: 3px 12px;
        font-size: 11px; color: #7fa5d8; letter-spacing: 1px;
        text-transform: uppercase; font-weight: 600; margin-right: 6px;
    }

    /* Divider */
    hr { border-color: #1e2d4a; }

    /* Section header */
    .section-title {
        font-size: 11px; font-weight: 700; letter-spacing: 3px;
        text-transform: uppercase; color: #4a6fa5;
        border-bottom: 1px solid #1e2d4a; padding-bottom: 8px;
        margin-bottom: 16px;
    }

    /* Table */
    .stDataFrame { background: #0f1929; border-radius: 8px; }
    thead tr th { background: #111827 !important; color: #4a6fa5 !important; }

    /* Hide streamlit branding */
    #MainMenu, footer, header { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div style='padding: 12px 0 20px 0;'>
            <div style='font-size:22px; font-weight:800; color:#f0f6ff; letter-spacing:-0.5px;'>📈 Market Dashboard</div>
            <div style='font-size:11px; color:#4a6fa5; letter-spacing:2px; text-transform:uppercase; margin-top:3px;'>Powered by Massive Market Data</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    api_key = st.text_input(
        "Polygon API Key",
        type="password",
        placeholder="Paste your API key…",
        help="Get a free key at massive.com",
    )

    st.markdown("---")

    ticker_input = st.text_input(
        "Search Ticker",
        value="AAPL",
        placeholder="e.g. AAPL, TSLA, MSFT…",
    ).upper().strip()

    timeframe = st.selectbox(
        "Chart Timeframe",
        options=["1W", "1M", "3M", "6M", "1Y", "2Y"],
        index=2,
    )

    chart_type = st.radio(
        "Chart Style",
        options=["Candlestick", "Line", "Area"],
        horizontal=True,
    )

    st.markdown("---")
    st.markdown(
        """
        <div style='font-size:11px; color:#4a6fa5; line-height:1.7;'>
        <b style='color:#7fa5d8;'>How to use</b><br>
        1. Enter your <a href='https://massive.com' target='_blank' style='color:#3b82f6;'>massive.com</a> API key above<br>
        2. Type any US stock ticker<br>
        3. Explore real-time price data, charts, and company details<br><br>
        Free tier supports 5 API calls/min.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ─── Main content ─────────────────────────────────────────────────────────────
if not api_key:
    st.markdown(
        """
        <div style='
            display:flex; flex-direction:column; align-items:center; justify-content:center;
            min-height:70vh; text-align:center;
        '>
            <div style='font-size:64px; margin-bottom:16px;'>🔑</div>
            <div style='font-size:32px; font-weight:800; color:#f0f6ff; letter-spacing:-1px;'>Enter your API Key</div>
            <div style='font-size:15px; color:#4a6fa5; margin-top:8px; max-width:400px; line-height:1.6;'>
                Paste your <a href='https://massive.com' target='_blank' style='color:#3b82f6;'>massive.com</a> API key
                in the sidebar to start exploring real-time market data.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

if not ticker_input:
    st.info("Enter a ticker symbol in the sidebar to get started.")
    st.stop()

# ─── Initialise API client ────────────────────────────────────────────────────
client = PolygonClient(api_key)

# ─── Fetch data ───────────────────────────────────────────────────────────────
with st.spinner(f"Fetching data for **{ticker_input}**…"):
    snapshot   = client.get_snapshot(ticker_input)
    details    = client.get_ticker_details(ticker_input)
    prev_close = client.get_prev_close(ticker_input)
    agg_df     = client.get_aggregates(ticker_input, timeframe)

if snapshot is None and details is None:
    st.error(
        f"❌ Could not find data for **{ticker_input}**. "
        "Check the ticker symbol and that your API key is valid."
    )
    st.stop()

# ─── Parse snapshot ───────────────────────────────────────────────────────────
day        = (snapshot or {}).get("day", {})
last_quote = (snapshot or {}).get("lastQuote", {})
last_trade = (snapshot or {}).get("lastTrade", {})
today_open = day.get("o")
today_high = day.get("h")
today_low  = day.get("l")
today_vol  = day.get("v")
today_vwap = day.get("vw")
last_price = last_trade.get("p") or day.get("c")
prev_c     = (snapshot or {}).get("prevDay", {}).get("c") or (prev_close or {}).get("c")
change     = last_price - prev_c if (last_price and prev_c) else None
change_pct = (change / prev_c * 100) if (change is not None and prev_c) else None

# ─── Parse details ────────────────────────────────────────────────────────────
co_name    = (details or {}).get("name", ticker_input)
co_desc    = (details or {}).get("description", "")
co_sector  = (details or {}).get("sic_description", "")
co_website = (details or {}).get("homepage_url", "")
co_mktcap  = (details or {}).get("market_cap")
co_shares  = (details or {}).get("weighted_shares_outstanding")
co_country = (details or {}).get("locale", "").upper()
co_exchange= (details or {}).get("primary_exchange", "")

# ─── Header ───────────────────────────────────────────────────────────────────
col_h1, col_h2 = st.columns([2, 1])
with col_h1:
    badges = ""
    if co_sector:  badges += f"<span class='badge'>{co_sector}</span>"
    if co_exchange: badges += f"<span class='badge'>{co_exchange}</span>"
    if co_country:  badges += f"<span class='badge'>{co_country}</span>"
    st.markdown(
        f"""
        <div class='ticker-header'>
            <div class='ticker-symbol'>{ticker_input}</div>
            <div class='ticker-name'>{co_name}</div>
            <div style='margin-top:10px;'>{badges}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_h2:
    if last_price:
        chg_class = "positive" if (change or 0) >= 0 else "negative"
        chg_arrow = "▲" if (change or 0) >= 0 else "▼"
        st.markdown(
            f"""
            <div style='text-align:right; padding-top:8px;'>
                <div style='font-family:"JetBrains Mono",monospace; font-size:42px; font-weight:600; color:#f0f6ff;'>{fmt_price(last_price)}</div>
                <div class='{chg_class}' style='font-family:"JetBrains Mono",monospace; font-size:18px; margin-top:4px;'>
                    {chg_arrow} {fmt_price(abs(change) if change else 0)} ({fmt_pct(abs(change_pct) if change_pct else 0)})
                </div>
                <div style='font-size:11px; color:#4a6fa5; margin-top:6px; text-transform:uppercase; letter-spacing:1px;'>
                    {datetime.now().strftime("%d %b %Y • %H:%M")} ET
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("---")

# ─── Key Metrics ──────────────────────────────────────────────────────────────
st.markdown("<div class='section-title'>Key Metrics</div>", unsafe_allow_html=True)

m1, m2, m3, m4, m5, m6 = st.columns(6)

def metric_card(label, value, sub=None, sub_class="neutral"):
    sub_html = f"<div class='metric-sub {sub_class}'>{sub}</div>" if sub else ""
    return f"""
    <div class='metric-card'>
        <div class='metric-label'>{label}</div>
        <div class='metric-value'>{value}</div>
        {sub_html}
    </div>
    """

with m1:
    st.markdown(metric_card("Open", fmt_price(today_open) if today_open else "—"), unsafe_allow_html=True)
with m2:
    st.markdown(metric_card("Day High", fmt_price(today_high) if today_high else "—"), unsafe_allow_html=True)
with m3:
    st.markdown(metric_card("Day Low", fmt_price(today_low) if today_low else "—"), unsafe_allow_html=True)
with m4:
    st.markdown(metric_card("Prev Close", fmt_price(prev_c) if prev_c else "—"), unsafe_allow_html=True)
with m5:
    st.markdown(metric_card("Volume", fmt_large_num(today_vol) if today_vol else "—"), unsafe_allow_html=True)
with m6:
    st.markdown(metric_card("Mkt Cap", fmt_large_num(co_mktcap) if co_mktcap else "—"), unsafe_allow_html=True)

# ─── Charts ───────────────────────────────────────────────────────────────────
st.markdown("<div class='section-title' style='margin-top:24px;'>Price History — " + timeframe + "</div>", unsafe_allow_html=True)

if agg_df is not None and not agg_df.empty:
    tab1, tab2, tab3 = st.tabs(["📊 Price Chart", "📉 Volume", "📈 Returns"])
    with tab1:
        render_price_chart(agg_df, ticker_input, chart_type)
    with tab2:
        render_volume_chart(agg_df, ticker_input)
    with tab3:
        render_returns_chart(agg_df, ticker_input)
else:
    st.warning("No historical data available for this ticker and timeframe.")

# ─── Company info + Quote ─────────────────────────────────────────────────────
st.markdown("---")
info_col, quote_col = st.columns([3, 2])

with info_col:
    st.markdown("<div class='section-title'>About</div>", unsafe_allow_html=True)
    if co_desc:
        st.markdown(
            f"<div style='color:#94a3b8; font-size:14px; line-height:1.7;'>{co_desc[:600]}{'…' if len(co_desc) > 600 else ''}</div>",
            unsafe_allow_html=True,
        )
    if co_website:
        st.markdown(f"[🌐 {co_website}]({co_website})", unsafe_allow_html=True)

with quote_col:
    st.markdown("<div class='section-title'>Live Quote</div>", unsafe_allow_html=True)
    bid  = last_quote.get("P") or last_quote.get("p")
    ask  = last_quote.get("S") or last_quote.get("s") or last_quote.get("P")
    spread = (ask - bid) if (bid and ask and ask != bid) else None

    quote_data = {
        "Field": ["Last Trade", "Bid", "Ask", "Spread", "VWAP", "Shares Out."],
        "Value": [
            fmt_price(last_price) if last_price else "—",
            fmt_price(bid)        if bid else "—",
            fmt_price(ask)        if ask else "—",
            fmt_price(spread)     if spread else "—",
            fmt_price(today_vwap) if today_vwap else "—",
            fmt_large_num(co_shares) if co_shares else "—",
        ],
    }
    st.dataframe(
        pd.DataFrame(quote_data),
        hide_index=True,
        use_container_width=True,
    )

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style='text-align:center; color:#1e2d4a; font-size:11px; letter-spacing:1px;
                text-transform:uppercase; margin-top:40px; padding-top:16px; border-top:1px solid #1e2d4a;'>
    Market data provided by Massive Market Data · Not financial advice
    </div>
    """,
    unsafe_allow_html=True,
)
