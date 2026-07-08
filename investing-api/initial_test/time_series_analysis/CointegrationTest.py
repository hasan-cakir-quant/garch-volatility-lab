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
    plt.xlabel('%s Price (TL)' % ts1)
    plt.ylabel('%s Price (TL)' % ts2)
    plt.title('%s and %s Price Scatterplot' % (ts1,ts2))
    plt.scatter(df[ts1],df[ts2])
    plt.show()

def plot_residual(df):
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
    thyaoRequester=InvestingPriceData("19581","D",startDate,endDate,"https://tvc4.forexpros.com/REDACTED/1572468035/10/10/63/history")
    pgsusRequester=InvestingPriceData("40456","D",startDate,endDate,"https://tvc4.forexpros.com/REDACTED/1572468035/10/10/63/history")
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
    res=sm.ols(formula="PGSUS ~ THYAO ",data=df).fit()
    beta_hr=res.params[1]
    df["res"]=df["PGSUS"]-beta_hr*df["THYAO"]
    plot_residual(df)
    cadf=ts.adfuller(df["res"])
    print(cadf)