from __future__ import annotations

from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf


APP_DIR = Path(__file__).resolve().parent
DEFAULT_HOLDINGS = APP_DIR / "data" / "holdings.csv"
BENCHMARKS = {"Nifty 50": "^NSEI", "Sensex": "^BSESN"}
REQUIRED_COLUMNS = ["symbol", "name", "theme", "quantity", "avg_buy_price", "target_weight"]
OPTIONAL_COLUMNS = ["broker_ltp", "invested", "current_value", "pnl", "net_chg_pct", "day_chg_pct"]
BROKER_COLUMNS = {"Instrument", "Qty.", "Avg. cost", "LTP", "Invested", "Cur. val", "P&L", "Net chg.", "Day chg."}

NAME_MAP = {
    "ANANDRATHI": "Anand Rathi Wealth", "APARINDS": "Apar Industries", "APOLLO": "Apollo Micro Systems",
    "ASMTEC": "ASM Technologies", "ASTRAMICRO": "Astra Microwave", "ATLANTAELE": "Atlanta Electricals",
    "AVALON": "Avalon Technologies", "AVANTIFEED": "Avanti Feeds", "BSE": "BSE", "CARTRADE": "CarTrade Tech",
    "CDSL": "CDSL", "CORONA": "Corona Remedies", "CUMMINSIND": "Cummins India", "DATAPATTNS": "Data Patterns",
    "DIXON": "Dixon Technologies", "EMMVEE": "Emmvee Photovoltaic Power", "ENRIN": "Siemens Energy India",
    "ETERNAL": "Eternal", "FORCEMOT": "Force Motors", "FRONTSP": "Frontier Springs", "GRSE": "Garden Reach Shipbuilders",
    "GVPIL": "GVK Power Infra", "GVT&D": "GE Vernova T&D India", "HFCL": "HFCL", "IFBIND": "IFB Industries",
    "IKS": "Inventurus Knowledge Solutions", "INDOTECH-BE": "Indo Tech Transformers", "JPOLYINVST": "Jindal Poly Investment",
    "KAYNES": "Kaynes Technology", "KPEL": "K.P. Energy", "KPITTECH": "KPIT Technologies", "KRISHNADEF": "Krishna Defence",
    "LINDEINDIA": "Linde India", "MCX": "Multi Commodity Exchange", "MOBAVENUE": "Mobavenue AI Tech",
    "MODINSU": "Modern Insulators", "NAM-INDIA": "Nippon Life India AMC", "NETWEB": "Netweb Technologies",
    "NH": "Narayana Hrudayalaya", "PARAS": "Paras Defence", "PERSISTENT": "Persistent Systems", "POLYCAB": "Polycab India",
    "POWERINDIA": "Hitachi Energy India", "PREMIERENE": "Premier Energies", "QPOWER-BE": "Quality Power Electrical",
    "RADICO": "Radico Khaitan", "RRKABEL": "R R Kabel", "SAILIFE": "Sai Life Sciences", "SAMBHV": "Sambhv Steel",
    "SEDEMAC": "Sedemac Mechatronics", "SOLARINDS": "Solar Industries", "TDPOWERSYS": "TD Power Systems",
    "TENNIND": "Tenneco Clean Air India", "THYROCARE": "Thyrocare Technologies", "TI": "Tilaknagar Industries",
    "TITAGARH": "Titagarh Rail Systems", "VIKRAMSOLR": "Vikram Solar", "VOLTAMP": "Voltamp Transformers",
    "WAAREEENER": "Waaree Energies", "WAAREEINDO": "Indosolar", "WAAREERTL": "Waaree Renewable Technologies",
}

THEME_MAP = {
    "ANANDRATHI": "Financialization", "BSE": "Financialization", "CDSL": "Financialization", "MCX": "Financialization",
    "NAM-INDIA": "Financialization", "JPOLYINVST": "Financialization", "APARINDS": "Power/Grid", "ATLANTAELE": "Power/Grid",
    "GVT&D": "Power/Grid", "INDOTECH-BE": "Power/Grid", "MODINSU": "Power/Grid", "POLYCAB": "Power/Grid",
    "POWERINDIA": "Power/Grid", "QPOWER-BE": "Power/Grid", "TDPOWERSYS": "Power/Grid", "VOLTAMP": "Power/Grid",
    "ENRIN": "Power/Grid", "AVALON": "AI/EMS", "DIXON": "AI/EMS", "KAYNES": "AI/EMS", "NETWEB": "AI/EMS",
    "ASMTEC": "IT/AI", "MOBAVENUE": "IT/AI", "PERSISTENT": "IT/AI", "KPITTECH": "IT/Auto Tech",
    "APOLLO": "Defense", "ASTRAMICRO": "Defense", "DATAPATTNS": "Defense", "GRSE": "Defense/Shipbuilding",
    "KRISHNADEF": "Defense", "PARAS": "Defense", "SOLARINDS": "Defense", "EMMVEE": "Solar/Renewables",
    "KPEL": "Renewables", "PREMIERENE": "Solar/Renewables", "VIKRAMSOLR": "Solar/Renewables",
    "WAAREEENER": "Solar/Renewables", "WAAREEINDO": "Solar/Renewables", "WAAREERTL": "Solar/Renewables",
    "FRONTSP": "Rail/Industrial", "TITAGARH": "Rail", "AVANTIFEED": "Seafood/Aquaculture", "CORONA": "Pharma",
    "SAILIFE": "Pharma", "NH": "Healthcare", "THYROCARE": "Healthcare", "IKS": "Healthcare/Tech",
    "RADICO": "Consumer/Alcohol", "TI": "Consumer/Alcohol", "IFBIND": "Consumer Durables",
    "CARTRADE": "Consumer Internet", "ETERNAL": "Consumer Internet", "CUMMINSIND": "Industrial/Power",
    "FORCEMOT": "Auto", "SEDEMAC": "Auto/Industrial", "TENNIND": "Auto/Industrial", "HFCL": "Telecom/Infra",
    "LINDEINDIA": "Industrial Gas", "GVPIL": "Power/Infra", "RRKABEL": "Cables/Electricals", "SAMBHV": "Metals/Steel",
}


st.set_page_config(page_title="Portfolio Dashboard", page_icon="P", layout="wide")


def inr(value: float) -> str:
    if pd.isna(value):
        return "-"
    return f"Rs {value:,.0f}"


def pct(value: float) -> str:
    if pd.isna(value):
        return "-"
    return f"{value:.2%}"


@st.cache_data(ttl=900)
def download_prices(symbols: tuple[str, ...], period: str) -> pd.DataFrame:
    try:
        data = yf.download(
            list(symbols),
            period=period,
            auto_adjust=True,
            progress=False,
            group_by="column",
            threads=True,
        )
    except Exception:
        return pd.DataFrame()

    if data.empty:
        return pd.DataFrame()

    close = data["Close"] if isinstance(data.columns, pd.MultiIndex) else data[["Close"]]
    if len(symbols) == 1 and list(close.columns) == ["Close"]:
        close.columns = list(symbols)
    return close.dropna(how="all").ffill()


def numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df.columns:
        return pd.Series(0.0, index=df.index)
    return pd.to_numeric(df[column].astype(str).str.replace(",", "", regex=False), errors="coerce").fillna(0.0)


def convert_broker_export(df: pd.DataFrame) -> pd.DataFrame:
    broker = df.copy()
    broker["Instrument"] = broker["Instrument"].fillna("").astype(str).str.strip()
    current_value = numeric_series(broker, "Cur. val")
    total_value = current_value.sum()
    converted = pd.DataFrame(
        {
            "symbol": broker["Instrument"] + ".NS",
            "name": broker["Instrument"].map(NAME_MAP).fillna(broker["Instrument"]),
            "theme": broker["Instrument"].map(THEME_MAP).fillna("Unclassified"),
            "quantity": numeric_series(broker, "Qty."),
            "avg_buy_price": numeric_series(broker, "Avg. cost"),
            "target_weight": current_value / total_value if total_value else 0.0,
            "broker_ltp": numeric_series(broker, "LTP"),
            "invested": numeric_series(broker, "Invested"),
            "current_value": current_value,
            "pnl": numeric_series(broker, "P&L"),
            "net_chg_pct": numeric_series(broker, "Net chg.") / 100,
            "day_chg_pct": numeric_series(broker, "Day chg.") / 100,
        }
    )
    return converted


def normalize_holdings(df: pd.DataFrame) -> pd.DataFrame:
    if BROKER_COLUMNS.issubset(set(df.columns)):
        df = convert_broker_export(df)

    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        st.error(
            "Unsupported CSV format. Upload either your broker holdings export "
            "or a dashboard CSV with: " + ", ".join(REQUIRED_COLUMNS)
        )
        st.stop()

    for column in OPTIONAL_COLUMNS:
        if column not in df.columns:
            df[column] = np.nan

    df = df[REQUIRED_COLUMNS + OPTIONAL_COLUMNS].copy()
    df["symbol"] = df["symbol"].fillna("").astype(str).str.strip()
    df["name"] = df["name"].fillna("").astype(str).str.strip()
    df["theme"] = df["theme"].fillna("Unclassified").astype(str).str.strip()
    for column in ["quantity", "avg_buy_price", "target_weight"] + OPTIONAL_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df["quantity"] = df["quantity"].fillna(0.0)
    df["avg_buy_price"] = df["avg_buy_price"].fillna(0.0)
    df["target_weight"] = df["target_weight"].fillna(0.0)
    return df


def load_holdings(uploaded_file) -> pd.DataFrame:
    if uploaded_file is not None:
        raw = uploaded_file.getvalue().decode("utf-8-sig")
        df = pd.read_csv(StringIO(raw))
    elif DEFAULT_HOLDINGS.exists():
        df = pd.read_csv(DEFAULT_HOLDINGS)
    else:
        st.info("Upload your holdings CSV using the sidebar to get started.")
        st.stop()
    return normalize_holdings(df)


def build_alerts(holdings: pd.DataFrame, themes: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, str]] = []
    for _, row in holdings.iterrows():
        if row["actual_weight"] >= 0.20:
            rows.append({"type": "Position size", "item": row["name"], "message": f"Above 20% at {pct(row['actual_weight'])}"})
        elif row["actual_weight"] >= 0.15:
            rows.append({"type": "Position size", "item": row["name"], "message": f"Above 15% at {pct(row['actual_weight'])}"})
        elif row["actual_weight"] >= 0.10:
            rows.append({"type": "Position size", "item": row["name"], "message": f"Above 10% at {pct(row['actual_weight'])}"})

        if row["return_from_buy"] <= -0.25:
            rows.append({"type": "Buy price", "item": row["name"], "message": f"Down more than 25% from buy price: {pct(row['return_from_buy'])}"})
        elif row["return_from_buy"] <= -0.15:
            rows.append({"type": "Buy price", "item": row["name"], "message": f"Down 15-25% from buy price: {pct(row['return_from_buy'])}"})

        if row["drawdown_from_peak"] <= -0.15:
            rows.append({"type": "Peak drawdown", "item": row["name"], "message": f"Down {pct(row['drawdown_from_peak'])} from period peak"})

    for _, row in themes[themes["target_gap"] > 0.03].iterrows():
        rows.append({"type": "Theme gap", "item": row["theme"], "message": f"Below target by {pct(row['target_gap'])}"})

    if not rows:
        rows.append({"type": "Status", "item": "Portfolio", "message": "No threshold alerts triggered"})
    return pd.DataFrame(rows)


def build_recommendations(
    holdings: pd.DataFrame,
    themes: pd.DataFrame,
    total_value: float,
    risk_profile: str,
    cash_to_deploy: float,
) -> pd.DataFrame:
    if total_value <= 0 or holdings.empty:
        return pd.DataFrame(columns=["priority", "action", "item", "rationale", "suggested_amount"])

    limits = {
        "Conservative": {"stock": 0.08, "theme": 0.25, "loser": -0.12},
        "Balanced": {"stock": 0.12, "theme": 0.32, "loser": -0.18},
        "Aggressive": {"stock": 0.18, "theme": 0.42, "loser": -0.25},
    }[risk_profile]
    rows: list[dict[str, object]] = []

    top_positions = holdings[holdings["actual_weight"] > limits["stock"]].sort_values("actual_weight", ascending=False)
    for _, row in top_positions.iterrows():
        excess_value = max(0.0, (row["actual_weight"] - limits["stock"]) * total_value)
        rows.append(
            {
                "priority": "High" if row["actual_weight"] >= limits["stock"] * 1.5 else "Medium",
                "action": "Trim / stop adding",
                "item": row["name"],
                "rationale": f"Position is {pct(row['actual_weight'])}, above the {pct(limits['stock'])} {risk_profile.lower()} single-stock guardrail.",
                "suggested_amount": excess_value,
            }
        )

    crowded_themes = themes[themes["actual_weight"] > limits["theme"]].sort_values("actual_weight", ascending=False)
    for _, row in crowded_themes.iterrows():
        rows.append(
            {
                "priority": "High",
                "action": "Diversify theme exposure",
                "item": row["theme"],
                "rationale": f"Theme is {pct(row['actual_weight'])}, above the {pct(limits['theme'])} guardrail. New money should avoid this theme unless targets are revised.",
                "suggested_amount": max(0.0, (row["actual_weight"] - limits["theme"]) * total_value),
            }
        )

    weak_positions = holdings[
        (holdings["return_from_buy"].notna())
        & (holdings["return_from_buy"] <= limits["loser"])
        & (holdings["actual_weight"] >= 0.01)
    ].sort_values("return_from_buy")
    for _, row in weak_positions.head(8).iterrows():
        rows.append(
            {
                "priority": "Medium",
                "action": "Review thesis before averaging",
                "item": row["name"],
                "rationale": f"Down {pct(row['return_from_buy'])} from average cost. Add only if business thesis and theme allocation still justify it.",
                "suggested_amount": 0.0,
            }
        )

    if cash_to_deploy > 0:
        add_candidates = holdings[
            (holdings["target_gap"] > 0)
            & (holdings["actual_weight"] < limits["stock"])
            & (holdings["return_from_buy"].fillna(0) > limits["loser"])
        ].copy()
        if not add_candidates.empty:
            add_candidates["deploy_score"] = (
                add_candidates["target_gap"] * 3
                + add_candidates["return_from_buy"].fillna(0).clip(lower=-0.20, upper=0.40)
                - add_candidates["actual_weight"]
            )
            add_candidates = add_candidates.sort_values("deploy_score", ascending=False).head(8)
            positive_gap_sum = add_candidates["target_gap"].clip(lower=0).sum()
            for _, row in add_candidates.iterrows():
                allocation = cash_to_deploy * row["target_gap"] / positive_gap_sum if positive_gap_sum else 0.0
                rows.append(
                    {
                        "priority": "High" if row["target_gap"] >= 0.02 else "Medium",
                        "action": "Candidate for new capital",
                        "item": row["name"],
                        "rationale": f"Below target by {pct(row['target_gap'])} and within the single-stock guardrail.",
                        "suggested_amount": allocation,
                    }
                )

    if not rows:
        rows.append(
            {
                "priority": "Low",
                "action": "Hold allocation",
                "item": "Portfolio",
                "rationale": "No concentration, drawdown, or target-gap rule was triggered. Review targets rather than forcing trades.",
                "suggested_amount": 0.0,
            }
        )

    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    result = pd.DataFrame(rows)
    result["priority_order"] = result["priority"].map(priority_order).fillna(9)
    return result.sort_values(["priority_order", "suggested_amount"], ascending=[True, False]).drop(columns="priority_order")


def build_cagr_playbook(holdings: pd.DataFrame, themes: pd.DataFrame, risk_profile: str) -> list[str]:
    top_weight = holdings["actual_weight"].max() if not holdings.empty else 0
    top_theme = themes.iloc[0] if not themes.empty else None
    weak_count = int((holdings["return_from_buy"].fillna(0) < -0.15).sum())
    cash_drag_note = "Deploy fresh cash only through target gaps; do not average losers automatically."
    points = [
        "Raise CAGR by making new capital compete for allocation, not by adding to every correction.",
        "Use target weights as the default decision rule; revise targets quarterly, not during daily volatility.",
        cash_drag_note,
    ]
    if top_weight >= 0.15:
        points.append(f"Largest position is {pct(top_weight)}. Future CAGR can fall if one winner becomes portfolio risk; cap position sizing before adding elsewhere.")
    if top_theme is not None and top_theme["actual_weight"] >= 0.35:
        points.append(f"Largest theme is {top_theme['theme']} at {pct(top_theme['actual_weight'])}. Add outside this theme unless conviction and target allocation are intentionally higher.")
    if weak_count:
        points.append(f"{weak_count} holdings are down more than 15% from average cost. Separate temporary price drawdown from thesis failure before averaging.")
    points.append(f"Current risk mode is {risk_profile}. Change it in the sidebar to tighten or loosen concentration guardrails.")
    return points



def calculate_snapshot(holdings: pd.DataFrame) -> dict[str, pd.DataFrame | pd.Series | float]:
    active = holdings[holdings["quantity"] > 0].copy()
    active["last_price"] = active["broker_ltp"]
    active["market_value"] = active["current_value"]

    missing_value = active["market_value"].isna() | (active["market_value"] <= 0)
    active.loc[missing_value, "market_value"] = active.loc[missing_value, "quantity"] * active.loc[missing_value, "last_price"].fillna(0)

    missing_price = active["last_price"].isna() | (active["last_price"] <= 0)
    active.loc[missing_price & (active["quantity"] > 0), "last_price"] = (
        active.loc[missing_price & (active["quantity"] > 0), "market_value"]
        / active.loc[missing_price & (active["quantity"] > 0), "quantity"]
    )

    total_value = active["market_value"].sum()
    if total_value <= 0:
        st.error("No current value found. Fill broker_ltp/current_value or enable Yahoo Finance prices.")
        st.stop()

    active["actual_weight"] = active["market_value"] / total_value
    active["return_from_buy"] = np.where(
        active["avg_buy_price"] > 0,
        active["last_price"] / active["avg_buy_price"] - 1,
        active["net_chg_pct"],
    )
    active["period_return"] = active["net_chg_pct"]
    active["drawdown_from_peak"] = np.nan
    active["target_gap"] = active["target_weight"] - active["actual_weight"]
    active["capital_gap"] = total_value * active["target_weight"] - active["market_value"]
    active["contribution"] = active["actual_weight"] * active["return_from_buy"]

    themes = (
        active.groupby("theme", as_index=False)
        .agg(market_value=("market_value", "sum"), target_weight=("target_weight", "sum"))
        .sort_values("market_value", ascending=False)
    )
    themes["actual_weight"] = themes["market_value"] / total_value
    themes["target_gap"] = themes["target_weight"] - themes["actual_weight"]

    return {
        "active": active.sort_values("market_value", ascending=False),
        "themes": themes,
        "portfolio_value": pd.Series(dtype=float),
        "portfolio_return": pd.Series([active["pnl"].sum() / active["invested"].sum() if active["invested"].sum() else np.nan]),
        "portfolio_drawdown": pd.Series(dtype=float),
        "correlation": pd.DataFrame(),
        "total_value": total_value,
        "mode": "Broker snapshot",
    }

def calculate_dashboard(holdings: pd.DataFrame, close: pd.DataFrame) -> dict[str, pd.DataFrame | pd.Series | float]:
    active = holdings[(holdings["quantity"] > 0) & (holdings["symbol"] != "")].copy()
    latest = close.iloc[-1].reindex(active["symbol"])
    active["last_price"] = active["symbol"].map(latest)
    active = active.dropna(subset=["last_price"]).copy()

    active["market_value"] = active["quantity"] * active["last_price"]
    total_value = active["market_value"].sum()
    active["actual_weight"] = active["market_value"] / total_value
    active["return_from_buy"] = np.where(
        active["avg_buy_price"] > 0,
        active["last_price"] / active["avg_buy_price"] - 1,
        np.nan,
    )

    active_symbols = active["symbol"].tolist()
    active_close = close[active_symbols].dropna(how="all").ffill()
    daily_values = active_close.mul(active.set_index("symbol")["quantity"], axis=1)
    portfolio_value = daily_values.sum(axis=1)
    portfolio_return = portfolio_value / portfolio_value.iloc[0] - 1
    portfolio_drawdown = portfolio_value / portfolio_value.cummax() - 1
    stock_drawdowns = active_close / active_close.cummax() - 1

    period_returns = active_close.iloc[-1] / active_close.iloc[0] - 1
    active["period_return"] = active["symbol"].map(period_returns)
    active["drawdown_from_peak"] = active["symbol"].map(stock_drawdowns.iloc[-1])
    active["target_gap"] = active["target_weight"] - active["actual_weight"]
    active["capital_gap"] = total_value * active["target_weight"] - active["market_value"]
    active["contribution"] = active["actual_weight"] * active["period_return"]

    themes = (
        active.groupby("theme", as_index=False)
        .agg(market_value=("market_value", "sum"), target_weight=("target_weight", "sum"))
        .sort_values("market_value", ascending=False)
    )
    themes["actual_weight"] = themes["market_value"] / total_value
    themes["target_gap"] = themes["target_weight"] - themes["actual_weight"]

    return {
        "active": active.sort_values("market_value", ascending=False),
        "themes": themes,
        "portfolio_value": portfolio_value,
        "portfolio_return": portfolio_return,
        "portfolio_drawdown": portfolio_drawdown,
        "correlation": active_close.pct_change().dropna(how="all").corr(),
        "total_value": total_value,
    }


def display_percent_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    display = df.copy()
    for column in columns:
        if column in display.columns:
            display[column] = display[column].map(pct)
    return display


st.title("Portfolio Dashboard")
st.caption("Track portfolio value, weights, drawdowns, themes, benchmark comparison, and rebalance gaps.")

with st.sidebar:
    st.header("Portfolio")
    uploaded = st.file_uploader("Upload holdings CSV", type=["csv"])
    use_live_prices = st.checkbox("Use Yahoo live history", value=False)
    period = st.selectbox("Price history", ["6mo", "1y", "2y", "5y"], index=1, disabled=not use_live_prices)
    risk_profile = st.selectbox("Recommendation style", ["Balanced", "Conservative", "Aggressive"], index=0)
    cash_to_deploy = st.number_input("New capital to deploy", min_value=0.0, value=0.0, step=10000.0)
    st.markdown("Required columns: `symbol`, `name`, `theme`, `quantity`, `avg_buy_price`, `target_weight`.")

holdings = load_holdings(uploaded)

with st.expander("Edit Holdings", expanded=False):
    edited = st.data_editor(
        holdings,
        use_container_width=True,
        num_rows="dynamic",
        column_config={
            "quantity": st.column_config.NumberColumn(format="%.4f"),
            "avg_buy_price": st.column_config.NumberColumn(format="%.2f"),
            "target_weight": st.column_config.NumberColumn(format="%.4f", help="Use decimals, e.g. 0.08 for 8%"),
        },
    )
    st.download_button(
        "Download edited holdings CSV",
        edited.to_csv(index=False).encode("utf-8"),
        "holdings_edited.csv",
        "text/csv",
    )

active_symbols = tuple(sorted(edited.loc[(edited["quantity"] > 0) & (edited["symbol"] != ""), "symbol"].unique()))

if not active_symbols:
    st.info("Fill `symbol`, `quantity`, and `avg_buy_price` for at least one holding to activate the dashboard.")
    left, right = st.columns(2)
    with left:
        st.subheader("Current Portfolio Template")
        st.dataframe(edited, use_container_width=True, height=520)
    with right:
        st.subheader("Theme Count")
        theme_count = edited.groupby("theme", as_index=False).size().sort_values("size", ascending=False)
        st.bar_chart(theme_count.set_index("theme"))
    st.stop()

if use_live_prices:
    symbols = tuple(sorted(set(active_symbols) | set(BENCHMARKS.values())))
    with st.spinner("Fetching Yahoo Finance prices..."):
        close = download_prices(symbols, period)

    if close.empty:
        st.warning("Yahoo Finance prices are unavailable. Showing broker snapshot analytics from holdings.csv.")
        dashboard = calculate_snapshot(edited)
        historical_available = False
        available_symbols = []
    else:
        available_symbols = [symbol for symbol in active_symbols if symbol in close.columns]
        missing_symbols = sorted(set(active_symbols) - set(available_symbols))
        if missing_symbols:
            st.warning("No Yahoo price data for: " + ", ".join(missing_symbols))
        if available_symbols:
            dashboard = calculate_dashboard(edited, close[available_symbols])
            historical_available = True
        else:
            st.warning("No active symbols returned Yahoo prices. Showing broker snapshot analytics from holdings.csv.")
            dashboard = calculate_snapshot(edited)
            historical_available = False
else:
    dashboard = calculate_snapshot(edited)
    historical_available = False
    close = pd.DataFrame()
    available_symbols = []

active = dashboard["active"]
themes = dashboard["themes"]
alerts = build_alerts(active, themes)
recommendations = build_recommendations(active, themes, dashboard["total_value"], risk_profile, cash_to_deploy)
cagr_playbook = build_cagr_playbook(active, themes, risk_profile)

total_value = dashboard["total_value"]
portfolio_return = dashboard["portfolio_return"]
portfolio_drawdown = dashboard["portfolio_drawdown"]

metric_cols = st.columns(4)
metric_cols[0].metric("Portfolio Value", inr(total_value))
metric_cols[1].metric("Return", pct(portfolio_return.iloc[-1]) if len(portfolio_return) else "-")
metric_cols[2].metric("Drawdown From Peak", pct(portfolio_drawdown.iloc[-1]) if len(portfolio_drawdown) else "-")
metric_cols[3].metric("Active Holdings", str(len(active)))

bench_cols = [symbol for symbol in BENCHMARKS.values() if symbol in close.columns]
if historical_available and bench_cols:
    benchmark_returns = close[bench_cols].iloc[-1] / close[bench_cols].iloc[0] - 1
    benchmark_rows = []
    for name, symbol in BENCHMARKS.items():
        if symbol in benchmark_returns.index:
            benchmark_rows.append(
                {
                    "benchmark": name,
                    "return": benchmark_returns[symbol],
                    "portfolio_vs_benchmark": portfolio_return.iloc[-1] - benchmark_returns[symbol],
                }
            )
    if benchmark_rows:
        st.subheader("Benchmark Comparison")
        st.dataframe(display_percent_columns(pd.DataFrame(benchmark_rows), ["return", "portfolio_vs_benchmark"]), use_container_width=True)

if historical_available:
    left, right = st.columns([2, 1])
    with left:
        st.subheader("Portfolio Value")
        st.line_chart(dashboard["portfolio_value"])
    with right:
        st.subheader("Drawdown")
        st.line_chart(dashboard["portfolio_drawdown"])
else:
    st.info("Historical charts and correlations need Yahoo Finance access. Snapshot tables below use your broker export.")

st.subheader("AI Recommendation Engine")
st.caption("Rule-based portfolio guidance from your holdings, allocation targets, concentration, and drawdowns. Not personalized financial advice.")
rec_view = recommendations.copy()
rec_view["suggested_amount"] = rec_view["suggested_amount"].map(inr)
st.dataframe(rec_view, use_container_width=True, hide_index=True)

with st.expander("CAGR Playbook", expanded=True):
    for point in cagr_playbook:
        st.write(f"- {point}")

st.subheader("Alerts")
st.dataframe(alerts, use_container_width=True, hide_index=True)

st.subheader("Holdings")
holding_view = active[
    [
        "name",
        "symbol",
        "theme",
        "last_price",
        "market_value",
        "actual_weight",
        "target_weight",
        "target_gap",
        "return_from_buy",
        "period_return",
        "drawdown_from_peak",
        "contribution",
    ]
].copy()
holding_view["last_price"] = holding_view["last_price"].map(lambda value: f"Rs {value:,.2f}")
holding_view["market_value"] = holding_view["market_value"].map(inr)
holding_view = display_percent_columns(
    holding_view,
    ["actual_weight", "target_weight", "target_gap", "return_from_buy", "period_return", "drawdown_from_peak", "contribution"],
)
st.dataframe(holding_view, use_container_width=True, hide_index=True)

left, right = st.columns(2)
with left:
    st.subheader("Theme Weightage")
    st.bar_chart(themes.set_index("theme")["actual_weight"])
with right:
    st.subheader("Target Gap")
    st.bar_chart(themes.set_index("theme")["target_gap"])

st.subheader("Where Next Capital Can Go")
next_capital = active[active["capital_gap"] > 0].sort_values(["target_gap", "drawdown_from_peak"], ascending=[False, True])
next_view = next_capital[["name", "symbol", "theme", "capital_gap", "target_gap", "return_from_buy", "drawdown_from_peak"]].copy()
next_view["capital_gap"] = next_view["capital_gap"].map(inr)
next_view = display_percent_columns(next_view, ["target_gap", "return_from_buy", "drawdown_from_peak"])
st.dataframe(next_view, use_container_width=True, hide_index=True)

if historical_available and not dashboard["correlation"].empty:
    st.subheader("Correlation Between Holdings")
    st.dataframe(dashboard["correlation"].round(2), use_container_width=True)
