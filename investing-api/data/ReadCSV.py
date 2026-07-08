import pandas as pd
class ReadCSV(object):
    """description of class"""
    def __init__(self,csv_url):
        self.url=csv_url

    def GetContent(self,parsedates=False):
        df=pd.read_csv(self.url,parse_dates=parsedates)
        return df