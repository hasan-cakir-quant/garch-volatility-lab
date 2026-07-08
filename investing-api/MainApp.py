# coding=utf8
"""Entry-point demo script: fetches daily THYAO price data for 2016 via
InvestingPriceData and prints the resulting DataFrame."""
#from InvestingCommentary import InvestingCommentary
import datetime
from data.InvestingPriceData import InvestingPriceData
# Date range for the price request (year 2016)
startDate =datetime.datetime(2016, 1, 1,0,0,0)
endDate=datetime.datetime(2017, 1, 1,0,0,0)
thyaoRequester=InvestingPriceData("THYAO","D",startDate,endDate)
# 'DF' asks the requester to return the result as a pandas DataFrame
thyaoData=thyaoRequester.GetResult('DF')
print(thyaoData)