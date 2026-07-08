#Book=Successfull Algoritm Trading
#Page=114
import datetime
import numpy as np
import pandas as pd 
from data.InvestingPriceData import InvestingPriceData
#Implementation of buy and hold strategy
#>2  you are doing very well
#<1 not good
def annualised_sharpe(returns, N=252):
    """
    Calculate the annualised Sharpe ratio of a returns stream based on a number
    of trading periods,N. N defaulst to 252,which then assumes a stream of 'daily returns'
    
    Similarly for hours N=252*(Trading Hours in a day)

    The function assumes that the returns are the excess of those compared to a benchmark
    """
    return np.sqrt(N)*returns.mean()/returns.std()

def equity_sharpe(ticker):
    startDate = datetime.datetime(2016, 1, 1, 0, 0,0)
    endDate=datetime.datetime(2019, 1, 1, 0, 0,0)
    investingPriceData=InvestingPriceData(ticker,"D",startDate,endDate,"https://tvc4.forexpros.com/REDACTED/1572468035/10/10/63/history")

    pdf=investingPriceData.GetResult('DF')
    pdf["daily_ret"]=pdf['Close'].pct_change()

    #Assume as average anual risk-free rate over the period of 10.5% and 20% is stopaj
    pdf["excess_daily_ret"]=pdf["daily_ret"]-0.085/252

    return annualised_sharpe(pdf["excess_daily_ret"])

def market_neutral_sharpe(ticker,benchmark):
    startDate = datetime.datetime(2016, 1, 1, 0, 0,0)
    endDate=datetime.datetime(2019, 1, 1, 0, 0,0)
    tickerData=InvestingPriceData(ticker,"D",startDate,endDate,"https://tvc4.forexpros.com/REDACTED/1572468035/10/10/63/history")
    benchData=InvestingPriceData(benchmark,"D",startDate,endDate,"https://tvc4.forexpros.com/REDACTED/1572468035/10/10/63/history")
    bench=benchData.GetResult('DF')
    tick=tickerData.GetResult('DF')

    tick["daily_ret"]=tick['Close'].pct_change()
    bench["daily_ret"]=bench['Close'].pct_change()

    #Create a new DataFrame to store the strategy information
    #The net returns are (long-short)/2 ,since there is twice the
    #the trading capital for this strategy
    strat=pd.DataFrame(index=tick.index)
    strat['net_ret']=(tick['daily_ret']-bench['daily_ret'])/2.0
    return annualised_sharpe(strat['net_ret'])


if __name__=="__main__":
    #THYAO
    print(equity_sharpe("19581"))

    #THYAO and BIST100 
    print(market_neutral_sharpe("19581","19155"))



