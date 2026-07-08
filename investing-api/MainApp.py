# coding=utf8
#from InvestingCommentary import InvestingCommentary
import datetime
from data.InvestingPriceData import InvestingPriceData
startDate =datetime.datetime(2016, 1, 1,0,0,0)
endDate=datetime.datetime(2017, 1, 1,0,0,0)
thyaoRequester=InvestingPriceData("19581","D",startDate,endDate,"https://tvc4.forexpros.com/REDACTED/1572468035/10/10/63/history")
thyaoData=thyaoRequester.GetResult('DF')
print(thyaoData)