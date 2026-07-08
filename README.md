# garch-volatility-lab

A personal research lab for GARCH-family volatility modeling and quantitative
trading, spanning three languages. It collects market data, models
volatility with GARCH-family models, runs time-series diagnostics, and
backtests simple trading strategies.

> **Disclaimer:** This project is for educational and research purposes only.
> Nothing here is financial advice. Use at your own risk.

## Repository layout

```
.
├── garch-backtest/     # C# / .NET console app — backtests a GARCH signal strategy
│   ├── data/           #   EF Core DbContext + entities (Symbol, WeeklyDatum)
│   └── models/         #   domain models (Investment)
│
├── investing-api/      # Python — data collection, analysis & backtesting
│   ├── apps/           #   entry-point scripts
│   ├── data/           #   data services (broker API + pluggable CSV price loader)
│   ├── strategy/       #   backtrader strategies (GARCH, RSI, SMA)
│   ├── backtest/       #   backtesting harness  (add your own strategies here)
│   ├── initial_test/   #   exploratory studies
│   │   ├── forecasting/            #   ML stock-index movement forecasting
│   │   ├── time_series_analysis/   #   cointegration, mean-reversion, Hurst, EWMA
│   │   └── performance_measurement/#   Sharpe ratio
│   └── researches/     #   Jupyter notebooks (efficient frontier, etc.)
│
└── r-projects/         # R — GARCH volatility modeling
    ├── garch-weekly/       #   weekly GARCH calculation
    └── garch-prediction/   #   eGARCH prediction & trading signals
```

## Prerequisites

- **Python 3.8+** — `pandas`, `numpy`, `requests`, `beautifulsoup4`,
  `backtrader`, `scikit-learn`, `statsmodels`, `pandas-datareader`, `pyodbc`,
  `QuantLib`
- **.NET Core 3.1 SDK** (for `garch-backtest`)
- **R** — `httr`, `jsonlite`, `xts`, `zoo`, `quantmod`, `tseries`, `forecast`,
  `rugarch`, `RODBC`, `PerformanceAnalytics`
- **SQL Server** (e.g. SQL Server Express) — several components read/write a
  database named `Investing` over a trusted (Windows-auth) connection.

## Configuration

This project originally used the **TD Ameritrade** market-data API. Provide
your own API key via an environment variable — it is **not** stored in the
code:

```bash
# Python & R read this from the environment
export TDA_API_KEY="your-api-key-here"
```

```r
# or, inside R
Sys.setenv(TDA_API_KEY = "your-api-key-here")
```

> **Note:** TD Ameritrade's developer API was retired following the Charles
> Schwab migration. To run the data-collection pieces against a live source
> you will need to adapt them to a currently supported broker/data API.

### Price data

`InvestingPriceData` is a **pluggable OHLCV loader**. Earlier revisions pulled
prices from a third-party site's private endpoint; scraping it violated that
site's terms of service, so the network code was removed. Point the loader at
your own data — a broker/vendor API you are licensed to use, or CSV files with
columns `Date, Open, High, Low, Close, Volume`:

```python
from data.InvestingPriceData import InvestingPriceData
df = InvestingPriceData("THYAO", "D", start_date, end_date, source="data/THYAO.csv").GetResult("DF")
```

Market-data files (`.xlsx`, `.xlsm`, `.csv`) are intentionally **not** tracked
in this repository — supply your own and point the scripts at them (look for
the `# replace with the path to your ... file` comments).

## Running

```bash
# C# backtest — project/solution files are not tracked; create one, then run:
cd garch-backtest && dotnet new console --force && dotnet run

# Python (run individual scripts from the investing-api root so imports resolve)
cd investing-api && python MainApp.py

# R
Rscript "r-projects/garch-weekly/GarchCalculation.R"
```

## License

[MIT](LICENSE)
