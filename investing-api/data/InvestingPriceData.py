import pandas as pd


class InvestingPriceData:
    """
    OHLCV price loader.

    NOTE: This class originally pulled prices from a third-party website's
    private endpoint. Scraping that site violates its terms of service, so
    the network code has been removed. Instead, supply your own market data
    from a source you are licensed to use (a broker/data-vendor API you have
    access to, or CSV exports) and point this loader at it.

    The default backend reads a CSV file with the columns:

        Date, Open, High, Low, Close, Volume

    Parameters
    ----------
    symbol : str
        Instrument identifier. Used to locate the default CSV
        (``data/<symbol>.csv``) when ``source`` is not given.
    resolution : str, optional
        Bar size, kept for API compatibility (e.g. "D", "60", "5").
        The default CSV backend does not resample; provide data already at
        the desired resolution.
    start_date, end_date : datetime, optional
        Inclusive date range used to slice the loaded series.
    source : str, optional
        Path to a CSV file. Defaults to ``data/<symbol>.csv``.
    """

    def __init__(self, symbol, resolution=None, start_date=None, end_date=None, source=None):
        self.symbol = symbol
        self.resolution = resolution
        self.start_date = start_date
        self.end_date = end_date
        self.source = source if source is not None else "data/{}.csv".format(symbol)

    def _Load(self):
        df = pd.read_csv(self.source, parse_dates=["Date"])
        df = df.set_index("Date").sort_index()
        if self.start_date is not None:
            df = df[df.index >= pd.to_datetime(self.start_date)]
        if self.end_date is not None:
            df = df[df.index <= pd.to_datetime(self.end_date)]
        return df[["Open", "High", "Low", "Close", "Volume"]]

    def __ToReadableJson(self, df):
        date_format = "%Y-%m-%d %H:%M:%S" if self.resolution in ["1", "5", "15", "30", "60"] else "%Y-%m-%d"
        return {
            "Date": [d.strftime(date_format) for d in df.index],
            "Close": df["Close"].tolist(),
            "Open": df["Open"].tolist(),
            "High": df["High"].tolist(),
            "Low": df["Low"].tolist(),
            "Volume": df["Volume"].tolist(),
        }

    def GetResult(self, result_type="DF"):
        """
        Return the price series.

        result_type:
            "DF" -> pandas DataFrame indexed by Date (default)
            "RJ" -> "readable JSON" dict of column lists
        """
        df = self._Load()
        if result_type == "RJ":
            return self.__ToReadableJson(df)
        return df


if __name__ == "__main__":
    import datetime

    start_date = datetime.datetime(2016, 1, 1)
    end_date = datetime.datetime(2017, 1, 1)
    # Provide your own CSV, e.g. data/THYAO.csv
    requester = InvestingPriceData("THYAO", "D", start_date, end_date)
    print(requester.GetResult("DF").tail())
