"""Client for the TD Ameritrade price-history REST API; fetches historical
OHLCV candles for a symbol and returns them as a date-indexed pandas DataFrame."""
import datetime
import requests
import json
import pandas as pd
import numpy as np

class AmeriTradeHistoryDataService:
      """Thin wrapper around the TD Ameritrade /pricehistory endpoint."""
      def __init__(self, apiKey):

        """
        Constructure to set up for historical price data from AmeriTrade
        
        """
        
        self.apiKey=apiKey

      def __ParseResponse(self,responseText):
          """Parse the JSON 'candles' array from an API response into a
          date-indexed OHLCV DataFrame. Raises ValueError if no candles exist."""
          data = json.loads(responseText)

          if "candles" not in data:
              raise ValueError("Data does not exist")
          dataHistory=data["candles"]
          df=pd.DataFrame(dataHistory)
          # API timestamps are epoch milliseconds; convert to datetime
          df['datetime'] = pd.to_datetime(df['datetime'], unit='ms')
          #dataHistory["datetime"] = [datetime.utcfromtimestamp(date).strftime(dateFormat) for date in dataHistory["datetime"]]
          df.columns=['Open','High','Low','Close','Volume','Date']
          df=df.set_index('Date')

          return df

      def GetHistoricalData(self,symbol,frequencyType,frequency,periodType=None,period=None,startDate=None,endDate=None,needExtendedHoursData=False):
        """
        Get historical data for symbol. 
        **Params**
        -symbol        : security symbol. Ex:AAPL,
        -frequencyType : the type of frequency(minute,daily,weekly,monthly) with which a new historical data is formed.
        -frequency     : the number of the frequencyType to be included in each historical data row.
        -period        : The number of periods to show.
        -periodType    : the type of period(day,month,year,ytd) to show.
        -endDate       : last date for historical data.
        -startDate     : first date for historical data.
        **Hints**
        Valid frequency Types by periodType (defaults marked with an asterisk):
        day: minute*
        month: daily, weekly*
        year: daily, weekly, monthly*
        ytd: daily, weekly*
        """
        #date should be converted to milliseconds since epoch
        if all(v is None for v in [periodType,period,startDate,endDate]):
            raise ValueError("Period or time internal should be provided.")
        epoch = datetime.datetime.utcfromtimestamp(0)
        apiurl="https://api.tdameritrade.com/v1/marketdata/"+symbol+"/pricehistory"
        url=apiurl+"?apikey="+self.apiKey+"&frequencyType="+frequencyType+"&frequency="+str(frequency)+"&needExtendedHoursData="+str(needExtendedHoursData)
        if (startDate is not None) & (endDate is not None):
            # Explicit date range: pass start/end as epoch-millisecond timestamps
            _startDate=int((startDate-epoch).total_seconds() * 1000.0)
            _endDate=int((endDate-epoch).total_seconds()*1000.0)
            url+="&startDate="+str(_startDate)+"&endDate="+str(_endDate)
        else:
            # Otherwise request a rolling window defined by period/periodType
            url+="&period="+str(period)+"&periodType="+periodType
        response = requests.request("GET", url)
        result=self.__ParseResponse(response.text)
        return result
