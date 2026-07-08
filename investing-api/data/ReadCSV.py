"""Small helper class that loads a CSV file (local path or URL) into a pandas
DataFrame."""
import pandas as pd
class ReadCSV(object):
    """Wraps a CSV location and reads it on demand via pandas."""
    def __init__(self,csv_url):
        self.url=csv_url

    def GetContent(self,parsedates=False):
        """Read the CSV into a DataFrame. `parsedates` is forwarded to pandas'
        parse_dates (a list of columns, or False to disable date parsing)."""
        df=pd.read_csv(self.url,parse_dates=parsedates)
        return df