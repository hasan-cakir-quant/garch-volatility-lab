"""Tests whether equity price series are mean-reverting using the Augmented
Dickey-Fuller test and the Hurst exponent, then batch-applies both across the
BIST universe loaded from an Excel workbook."""
import statsmodels.tsa.stattools as ts
from datetime import datetime
from numpy import cumsum,log,polyfit,sqrt,std,subtract
from numpy.random import randn
from data.InvestingPriceData import InvestingPriceData
import pandas as pd
import pandas_datareader.data as web
#Test Equity=THYAO


#Augmented Dickey Fuller Test
#ADF hypothesis testing null hyphotesis
#Null hypothesis=Test Statistic must be smaller than critical values, thus time series is mean reverting,not random walk.
#startDate = datetime(2016, 1, 1, 0, 0,0)
#endDate=datetime(2018, 12, 31, 0, 0,0)
#investingPriceData=InvestingPriceData("THYAO","D",startDate,endDate)

#price_data=investingPriceData.GetResult('DF')
#print(ts.adfuller(price_data['Close'],1))
'''
Example ADF=
(-2.2154224309128416, test-statistic
  0.2006956956506975, p-value
  1, 
  248, data-points
   {'1%': -3.4569962781990573, 
   '5%': -2.8732659015936024,  Critical Value of test statistic
   '10%': -2.573018897632674}, 
  347.6621050843732)

  Result=Not mean reverting, it is random walk. test-statistic is bigger than critical values.
'''


#Testing for Stationary-Hurst Exponent
#Identify whether a series is mean reverting,random walking or trending.
#Hurst<0.5 is mean reverting.
#H=0.5 is a Geometric Brownian Motion
#H>0.5 is trending

def hurst(ts):
    """Returns the Hurst Exponent of the time series vector ts"""
    # Create the range of lag values
    lags = range(2, 100)
    # Calculate the array of the variances of the lagged differences
    tau = [sqrt(std(subtract(ts[lag:], ts[:-lag]))) for lag in lags]
    # Use a linear fit to estimate the Hurst Exponent
    poly = polyfit(log(lags), log(tau), 1)
    # Return the Hurst exponent from the polyfit output
    return poly[0]*2.0
#Create a Geometric Brownian Motion,Mean-Reverting and Trending Series
#gbm=log(cumsum(randn(100000))+1000)
#mr=log(randn(100000)+1000)
#tr=log(cumsum(randn(100000)+1)+1000)

#print("Hurst(GBM):     %s"% hurst(gbm))
#print("Hurst(MR):      %s"% hurst(mr))
#print("Hurst(TR):      %s"% hurst(tr))
amzn=web.DataReader("AMZN","yahoo",datetime(2000,1,1),datetime(2015,1,1))
print("Hurst(THYAO):   %s"% hurst(amzn['Adj Close']))

def calculate_adfuller(equity):
    """Run the ADF test on an equity's 2016-2019 close prices; returns a result
    dict with the raw adfuller output or an error flag."""
    result={"Data":[],"IsSuccess":True,"ErrorMessage":""}
    try:
        startDate = datetime(2016, 1, 1, 0, 0,0)
        endDate=datetime(2019, 12, 15, 0, 0,0)
        investingPriceData=InvestingPriceData(equity["Investing Id"],"D",startDate,endDate)

        price_data=investingPriceData.GetResult('DF')
        adfuller_test=ts.adfuller(price_data['Close'],1)
        result["Data"]=adfuller_test
    except:
        result["IsSuccess"]=False
        result["ErrorMessage"]=sys.exc_info()[0]
    return result
def calculate_hurst(equity):
    """Compute the Hurst exponent of an equity's 2016-2019 close prices; returns
    a result dict with the value or an error flag."""
    result={"Data":[],"IsSuccess":True,"ErrorMessage":""}
    try:
        startDate = datetime(2016, 1, 1, 0, 0,0)
        endDate=datetime(2019, 12, 15, 0, 0,0)
        investingPriceData=InvestingPriceData(equity["Investing Id"],"D",startDate,endDate)

        price_data=investingPriceData.GetResult('DF')
        hurst_test=hurst(price_data['Close'])
        print(hurst_test)
        result["Data"]=hurst_test
    except:
        result["IsSuccess"]=False
        result["ErrorMessage"]=sys.exc_info()[0]
    return result


def apply_hurst():
    """Compute the Hurst exponent for the first few BIST equities and, for
    reference, for synthetic GBM/mean-reverting/trending series; print results."""
    bist_equities=pd.read_excel('BİST Ulusal Tüm Bileşenler.xlsm',sheet_name="BİST Ulusal Tüm Bileşenler", index_col=2)  # replace with the path to your XLSM file
    bist_equities=bist_equities[:5]
    final_result=pd.DataFrame(index=bist_equities.index)
    #print(final_result)
    gbm=log(cumsum(randn(100000))+1000)
    mr=log(randn(100000)+1000)
    tr=log(cumsum(randn(100000)+1)+1000)

    hurst_gbm=hurst(gbm)
    hurst_mr=hurst(mr)
    hurst_tr=hurst(tr)

    for index, row in bist_equities.iterrows():
          print("%s start. Go go go !" %row["Name"])
          final_result.at[index,"Name"]=row["Name"]
          #print(final_result)
          res=calculate_hurst(row)
          #print(res)
          if res["IsSuccess"] is True:
            final_result.at[index,"Stock Hurst"]=res["Data"]
            final_result.at[index,"Geometric Brownian Motion"]=hurst_gbm
            final_result.at[index,"Mean Reverting"]=hurst_mr
            final_result.at[index,"Trending"]=hurst_tr

          else:
            final_result.at[index,"Error"]="There is an error!"
    #final_result.to_excel("mean_reverting_hurst_result_daily.xlsx")
    print(final_result)

def apply_adfuller():
    """Run the ADF test across all BIST equities and export the test statistic
    and 1/5/10% critical values to an Excel file."""
    bist_equities=pd.read_excel('BİST Ulusal Tüm Bileşenler.xlsm',sheet_name="BİST Ulusal Tüm Bileşenler", index_col=2)  # replace with the path to your XLSM file
    #bist_equities=bist_equities[:1]
    final_result=pd.DataFrame(index=bist_equities.index)
    #print(final_result)
    for index, row in bist_equities.iterrows():
          print("%s start. Go go go !" %row["Name"])
          final_result.at[index,"Name"]=row["Name"]
          #print(final_result)
          res=calculate_adfuller(row)
          #print(res)
          if res["IsSuccess"] is True:
            final_result.at[index,"Test Statistic"]=res["Data"][0]
            final_result.at[index,"1% Critical Value"]=res["Data"][4]["1%"]
            final_result.at[index,"10% Critical Value"]=res["Data"][4]["10%"]
            final_result.at[index,"5% Critical Value"]=res["Data"][4]["5%"]

          else:
            final_result.at[index,"Error"]="There is an error!"
    final_result.to_excel("mean_reverting_result_daily.xlsx")
    print(final_result)

#if __name__ == '__main__':
    #apply_hurst()
   
   


