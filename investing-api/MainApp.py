# coding=utf8
#from InvestingCommentary import InvestingCommentary
import datetime
from data.InvestingPriceData import InvestingPriceData
startDate =datetime.datetime(2016, 1, 1,0,0,0)
endDate=datetime.datetime(2017, 1, 1,0,0,0)
thyaoRequester=InvestingPriceData("THYAO","D",startDate,endDate)
thyaoData=thyaoRequester.GetResult('DF')
print(thyaoData)