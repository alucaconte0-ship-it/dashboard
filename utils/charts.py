import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import streamlit as st

_DARK_BG = "#0a0e1a"
_GRID = "#1e2d4a"
_TEXT = "#94a3b8"
_GREEN = "#10b981"
_RED = "#ef4444"
_BLUE = "#3b82f6"

_LAYOUT_BASE = dict(
    paper_bgcolor=_DARK_BG,
    plot_bgcolor=_DARK_BG,
    font=dict(color=_TEXT, family="JetBrains Mono, monospace"),
    xaxis=dict(gridcolor=_GRID, showgrid=True, zeroline=False),
    yaxis=dict(gridcolor=_GRID, showgrid=True, zeroline=False),
    margin=dict(l=10, r=10, t=30, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
)


def render_price_chart(df: pd.DataFrame, ticker: str, chart_type: str):
    fig = go.Figure()

    if chart_type == "Candlestick":
        fig.add_trace(go.Candlestick(
            x=df["date"], open=df["open"], high=df["high"],
            low=df["low"], close=df["close"],
            increasing_line_color=_GREEN, decreasing_line_color=_RED,
            name=ticker,
        ))
    elif chart_type == "Line":
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["close"],
            mode="lines", line=dict(color=_BLUE, width=2),
            name=ticker,
        ))
    else:  # Area
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["close"],
            mode="lines", fill="tozeroy",
            line=dict(color=_BLUE, width=2),
            fillcolor="rgba(59,130,246,0.15)",
            name=ticker,
        ))

    fig.update_layout(**_LAYOUT_BASE, height=420)
    st.plotly_chart(fig, use_container_width=True)


def render_volume_chart(df: pd.DataFrame, ticker: str):
    colors = [_GREEN if c >= o else _RED for c, o in zip(df["close"], df["open"])]
    fig = go.Figure(go.Bar(
        x=df["date"], y=df["volume"],
        marker_color=colors, name="Volume",
    ))
    fig.update_layout(**_LAYOUT_BASE, height=320)
    st.plotly_chart(fig, use_container_width=True)


def render_returns_chart(df: pd.DataFrame, ticker: str):
    df = df.copy()
    df["return"] = df["close"].pct_change() * 100
    colors = [_GREEN if r >= 0 else _RED for r in df["return"].fillna(0)]
    fig = go.Figure(go.Bar(
        x=df["date"], y=df["return"],
        marker_color=colors, name="Daily Return %",
    ))
    fig.update_layout(**_LAYOUT_BASE, height=320,
                      yaxis=dict(gridcolor=_GRID, showgrid=True, zeroline=True,
                                 zerolinecolor=_GRID, ticksuffix="%"))
    st.plotly_chart(fig, use_container_width=True)
