#Book=Successfull Algoritm Trading
#Page=114
"""Sharpe-ratio experiments: computes the annualised Sharpe ratio for a
buy-and-hold equity (excess over a risk-free rate) and for a market-neutral
long/short position against a benchmark index."""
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
    # Sharpe = sqrt(N) * mean(excess returns) / std(excess returns)
    return np.sqrt(N)*returns.mean()/returns.std()

def equity_sharpe(ticker):
    """Annualised Sharpe ratio of a buy-and-hold position in `ticker`, using
    daily returns in excess of an assumed constant risk-free rate."""
    startDate = datetime.datetime(2016, 1, 1, 0, 0,0)
    endDate=datetime.datetime(2019, 1, 1, 0, 0,0)
    investingPriceData=InvestingPriceData(ticker,"D",startDate,endDate)

    pdf=investingPriceData.GetResult('DF')
    pdf["daily_ret"]=pdf['Close'].pct_change()

    #Assume as average anual risk-free rate over the period of 10.5% and 20% is stopaj
    pdf["excess_daily_ret"]=pdf["daily_ret"]-0.085/252

    return annualised_sharpe(pdf["excess_daily_ret"])

def market_neutral_sharpe(ticker,benchmark):
    """Annualised Sharpe ratio of a market-neutral strategy: long `ticker`,
    short `benchmark`, net return = (long - short)/2."""
    startDate = datetime.datetime(2016, 1, 1, 0, 0,0)
    endDate=datetime.datetime(2019, 1, 1, 0, 0,0)
    tickerData=InvestingPriceData(ticker,"D",startDate,endDate)
    benchData=InvestingPriceData(benchmark,"D",startDate,endDate)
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
    print(equity_sharpe("THYAO"))

    #THYAO and BIST100 
    print(market_neutral_sharpe("THYAO","19155"))



