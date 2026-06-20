# Portfolio Dashboard

Interactive Streamlit dashboard for your Indian equity portfolio using Yahoo Finance.

## Setup

```bash
cd /Users/vishnu/portfolio_dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Data

The starter file is:

```text
data/holdings.csv
```

It contains the 66 stocks from your screenshot. Fill these columns before using the live dashboard:

- `symbol`: Yahoo Finance symbol, usually ending in `.NS`
- `quantity`: shares held
- `avg_buy_price`: your average buy price
- `target_weight`: target allocation as a decimal, e.g. `0.08` for 8%

The dashboard ignores rows where `quantity` is `0` or `symbol` is blank.

## Dashboard Sections

- Portfolio value
- Return over selected period
- Drawdown from peak
- Nifty 50 and Sensex comparison
- Holding weightage
- Theme weightage
- Position-size alerts
- Buy-price drawdown alerts
- Target allocation gap
- Suggested next-capital candidates
- Correlation between holdings

This is an analytics tool, not investment advice. Validate symbols and prices before making allocation decisions.
# Portfolio_Dashboard
