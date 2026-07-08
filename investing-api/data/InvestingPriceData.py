import requests
from bs4 import BeautifulSoup
import re
import pandas as pd

import time
from datetime import datetime
import json
'''
Resolution Values;
1  =1 minutes
5  =5 minutes
15 =15 Minutes
30 =30 Minutes
60 =1 Hour
D  =1 Day
W  =1 Week
M  =1 Month

Timezone=Europe/Istanbul
'''
class InvestingPriceData:
    """description of class"""
    def __init__(self,investingSymbol,resolution,startDate,endDate,url):
        self.investingSymbol = investingSymbol
        self.resolution = resolution
        self.startDate = startDate
        self.endDate = endDate
        self.url=url
       
    def __GetHeaders(self):
        headers = headers = {
            'Connection': "keep-alive",
            'Accept': "*/*",
            'Origin': "https://tvc-invdn-com.akamaized.net",
            'User-Agent': "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/78.0.3904.70 Safari/537.36",
            'Content-Type': "text/plain",
            'Sec-Fetch-Site': "cross-site",
            'Sec-Fetch-Mode': "cors",
            'Referer': "https://tvc-invdn-com.akamaized.net/web/1.12.26/index57-prod.html?carrier=REDACTED^&time=1572468035^&domain_ID=10^&lang_ID=10^&timezone_ID=63^&version=1.12.26^&locale=tr^&timezone=Europe/Istanbul^&pair_ID=19581^&interval=D^&session=session^&prefix=tr^&suffix=^&client=1^&user=REDACTED^&family_prefix=tvc4^&init_page=instrument^&sock_srv=https://stream266.forexpros.com:443^&m_pids=^&watchlist=^&geoc=TR",
            'Accept-Encoding': "gzip, deflate, br",
            'Accept-Language': "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
            'Cache-Control': "no-cache",
            'Host': "tvc4.forexpros.com",
            'cache-control': "no-cache"
        }
        return headers
    def __GetParamaters(self):
        fromUnixTime=time.mktime(self.startDate.timetuple())
        toUnixTime=time.mktime(self.endDate.timetuple())
        querystring = {"symbol":self.investingSymbol,"resolution":self.resolution,"from":fromUnixTime,"to":toUnixTime}
        return querystring
   
    def __GetContent(self):
        headers=self.__GetHeaders()
        params=self.__GetParamaters()
        response = requests.request("GET", self.url, headers=headers, params=params)
       
        return response.text
    def __ParseResultReadableJson(self,content):
        priceJson = json.loads(content)
        dateTimes=priceJson.get("t")
        closePrices=priceJson.get("c")
        openPrices=priceJson.get("o")
        highPrices=priceJson.get("h")
        lowPrices=priceJson.get("l")
        volumes=priceJson.get("v")
        dateFormat='%Y-%m-%d %H:%M:%S' if self.resolution in ['1','5','15','30','60'] else '%Y-%m-%d'
        data={
            "Date":[datetime.utcfromtimestamp(date).strftime(dateFormat) for date in dateTimes],
            "Close":closePrices,
            "Open":openPrices,
            "High":highPrices,
            "Low":lowPrices,
            "Volume":volumes
            }
        return data
    """
    Result Types=
    RJ=Readable Json
    DF=Dataframe
    """
    def GetResult(self,result_type=""):
        result=self.__GetContent()
        if result_type is "RJ":
            return self.__ParseResultReadableJson(result)
        elif result_type is "DF":
            df= pd.DataFrame.from_dict(self.__ParseResultReadableJson(result))
            df["Date"]=pd.to_datetime(df["Date"])
            df.set_index("Date",inplace=True)
            return df;
        return result



thyaoRequester=InvestingPriceData("19581","D",startDate,endDate,"https://tvc4.forexpros.com/REDACTED/1572468035/10/10/63/history")
thyaoData=thyaoRequester.GetResult('DF')
print(thyaoDate.tail())
