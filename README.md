---
title: Portfolio Dashboard
emoji: 📊
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
---

# Portfolio Dashboard

Interactive Streamlit dashboard for tracking and analyzing an Indian equity portfolio using Yahoo Finance live data.

**Features:** portfolio value tracking, return & drawdown analysis, Nifty 50 / Sensex comparison, theme weightage, position-size alerts, buy-price drawdown alerts, target allocation gaps, next-capital recommendations, and correlation matrix.

## Setup

```bash
git clone https://github.com/Vishnu-Kommareddy/Portfolio_Dashboard.git
cd Portfolio_Dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Data

Create `data/holdings.csv` with at least these columns:

| Column | Description | Example |
|---|---|---|
| `symbol` | Yahoo Finance symbol (`.NS` for NSE) | `RELIANCE.NS` |
| `quantity` | Shares held | `100` |
| `avg_buy_price` | Average buy price | `2500.00` |
| `target_weight` | Target allocation (decimal) | `0.08` |
| `name` | Display name | `Reliance Industries` |
| `theme` | Portfolio theme category | `Power/Grid` |

You can also upload your broker's CSV export directly in the sidebar — the dashboard auto-detects formats from supported brokers.

Rows with `quantity = 0` or blank `symbol` are ignored.

## Dashboard Sections

- Portfolio value & return over selected period
- Drawdown from peak
- Nifty 50 and Sensex comparison
- Holding weightage & theme weightage
- Position-size alerts (10% / 15% / 20% thresholds)
- Buy-price drawdown alerts (15% / 25% thresholds)
- Target allocation gap analysis
- Suggested next-capital deployment candidates
- Correlation between holdings
- AI recommendation engine (rule-based portfolio guidance)

## Deploy (Free)

**Streamlit Community Cloud** — one-click deployment from this GitHub repo:

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click **"Deploy an app"**
4. Select this repo, branch `main`, entry point `app.py`
5. Click **Deploy**

Your dashboard will be live at `https://<app-name>.streamlit.app`. It auto-redeploys on every push to `main`.

## Disclaimer

This is an analytics tool, not investment advice. Validate symbols and prices before making allocation decisions.
