# oil_dashboard.py
# Dashboard showing yearly average WTI Crude Oil Prices (Yahoo Finance)

import pandas as pd
import yfinance as yf
from dash import Dash, dcc, html
import plotly.express as px

# oil_dashboard.py
# Dashboard showing yearly average WTI Crude Oil Prices (Yahoo Finance)

import pandas as pd
import yfinance as yf
from dash import Dash, dcc, html
import plotly.express as px

# -------- STEP 1: Fetch Data (robust) --------
data = yf.download("CL=F", start="1990-01-01", auto_adjust=False, progress=False)

# If yfinance returns a MultiIndex for columns (unlikely for a single ticker), flatten it
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

# Find a usable “close-like” column
possible_close_names = ["Close", "Adj Close", "close", "adj close", "adjclose", "AdjClose"]
price_col = next((c for c in possible_close_names if c in data.columns), None)

if price_col is None:
    raise RuntimeError(
        f"Couldn't find a closing price column. Columns returned were: {list(data.columns)}"
    )

# Standardize to a single column named "Price"
df = (
    data[[price_col]]
    .rename(columns={price_col: "Price"})
    .dropna()
)
df["Year"] = df.index.year

# Aggregate to annual average (guaranteed 1-D)
annual_data = (
    df.groupby("Year", as_index=False)["Price"]
      .mean()
      .rename(columns={"Price": "Average Price"})
)

# -------- STEP 2: Create Figure --------
fig = px.line(
    annual_data,
    x="Year",
    y="Average Price",
    title="Average WTI Crude Oil Prices by Year (CL=F)",
    markers=True
)

# -------- STEP 3: Build the Dash App Layout --------
app = Dash(__name__)
app.title = "Oil Prices Dashboard"

app.layout = html.Div(
    children=[
        html.H1("Oil Prices Dashboard"),
        html.P("Average yearly WTI Crude Oil price from Yahoo Finance (ticker: CL=F)."),
        dcc.Graph(id="oil-price-chart", figure=fig),
    ],
    style={"width": "80%", "margin": "auto", "textAlign": "center"},
)

# -------- STEP 4: Run the App --------
if __name__ == "__main__":
    app.run(debug=True)  # visit http://127.0.0.1:8050

