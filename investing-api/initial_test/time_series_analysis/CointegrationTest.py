"""Cointegrated Augmented Dickey-Fuller (CADF) test for a pairs-trading
candidate (THYAO vs PGSUS): regresses one price series on the other to get the
hedge ratio, then runs an ADF test on the residual spread for stationarity."""
from data.InvestingPriceData import InvestingPriceData
import datetime
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
from pandas_datareader import data
import statsmodels.tsa.stattools as ts
import statsmodels.formula.api as sm
from pandas.plotting import register_matplotlib_converters

#Test Equity 1=THYAO - 19581
#Test Equity 2=PGSUS - 40456
register_matplotlib_converters()



#Cointegrated Augmented Dickey Fuller Test
#Detemines the optimal hedge ratio by performing a linear regression againts two time series 
#and then test for stationarity under the linear combination.

def plot_price_series(df,ts1,ts2):
    """Plot the two price series ts1 and ts2 over time on a shared axis."""
    months=mdates.MonthLocator() #every month
    fig,ax=plt.subplots()
    ax.plot(df.index,df[ts1],label=ts1)
    ax.plot(df.index,df[ts2],label=ts2)
    ax.xaxis.set_major_locator(months)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    #ax.set_xlim(datetime.datetime(2016,1,1),datetime.datetime(2017,1,1))
    ax.grid(True)
    fig.autofmt_xdate()
    plt.xlabel('Month/Year')
    plt.ylabel('Price (TL)')
    plt.title('%s and %s Daily Prices' % (ts1,ts2))
    plt.legend()
    #plt.plot(df["Date"],df[ts1])
    #plt.plot(df["Date"],df[ts2])
    plt.show()

def plot_scatter_series(df,ts1,ts2):
    """Scatter-plot ts1 against ts2 to visualise their linear relationship."""
    plt.xlabel('%s Price (TL)' % ts1)
    plt.ylabel('%s Price (TL)' % ts2)
    plt.title('%s and %s Price Scatterplot' % (ts1,ts2))
    plt.scatter(df[ts1],df[ts2])
    plt.show()

def plot_residual(df):
     """Plot the regression residual (the spread) stored in df['res'] over time."""
     months=mdates.MonthLocator() #every month
     fig,ax=plt.subplots()
     ax.plot(df.index,df["res"],label="Residuals")
     ax.xaxis.set_major_locator(months)
     ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
     #ax.set_xlim(datetime.datetime(2016,1,1),datetime.datetime(2017,1,1))
     ax.grid(True)
     fig.autofmt_xdate()
     plt.xlabel('Month/Year')
     plt.ylabel('Price (TL)')
     plt.title('Residual Plot')
     plt.legend()
     plt.plot(df["res"])
     plt.show()


if __name__=="__main__":
    startDate =datetime.datetime(2016, 1, 1,0,0,0)
    endDate=datetime.datetime(2017, 1, 1,0,0,0)
    thyaoRequester=InvestingPriceData("THYAO","D",startDate,endDate)
    pgsusRequester=InvestingPriceData("PGSUS","D",startDate,endDate)
    thyaoData=thyaoRequester.GetResult('DF')
    pgsusData=pgsusRequester.GetResult('DF')
    #arex=data.DataReader("AREX","yahoo",startDate,endDate);
    #wll=data.DataReader("WLL","yahoo",startDate,endDate);
    print(thyaoData.index)
    df=pd.DataFrame(index=thyaoData.index)
    df["THYAO"]=thyaoData["Close"]
    df["PGSUS"]=pgsusData["Close"]
    
    #df["AREX"]=arex["Adj Close"]
    #df["WLL"]=wll["Adj Close"]
    
    print(df)
    #Plot two time series
    plot_price_series(df,"THYAO","PGSUS")
    plot_scatter_series(df,"THYAO","PGSUS")
    # OLS regression of PGSUS on THYAO; the slope is the hedge ratio (beta)
    res=sm.ols(formula="PGSUS ~ THYAO ",data=df).fit()
    beta_hr=res.params[1]
    # Residual = spread of the hedged pair; test it for stationarity below
    df["res"]=df["PGSUS"]-beta_hr*df["THYAO"]
    plot_residual(df)
    # ADF on the residual: a test statistic below the critical values implies a
    # stationary (mean-reverting) spread, i.e. the pair is cointegrated
    cadf=ts.adfuller(df["res"])
    print(cadf)