# GarchCalculation.R
# Fetches weekly price history for each symbol (TD Ameritrade API), fits a
# GARCH(1,1) volatility model on rolling 500-week windows, and stores the
# one-step-ahead forecast in the dbo.WeeklyData SQL Server table.

require("httr")
require("jsonlite")
library(xts)
library(zoo)
library(quantmod)
library(tseries)
library(forecast)
library(rugarch)
library(RODBC)
library(PerformanceAnalytics)

apikey <- Sys.getenv("TDA_API_KEY")  # set via environment variable, e.g. Sys.setenv(TDA_API_KEY = "...")
CalculateGarch<-function(con,symbol,lastUpdatedDate,currentDate){
  endDate<-currentDate
  # Look back 502 weeks so the 500-week rolling window has enough history
  startDate<-lastUpdatedDate - as.difftime(502,unit="weeks")
  # TD Ameritrade expects dates as milliseconds since the Unix epoch
  startDateSinceEpoch <- as.integer(startDate)*1000
  endDateSinceEpoch<-as.integer(endDate)*1000
  symbol<-symbol




  #Get Historical Data
  #Create API Url for historical data
  call_historical <- sprintf("https://api.tdameritrade.com/v1/marketdata/%s/pricehistory?apikey=%s&periodType=year&frequencyType=weekly&frequency=1&startDate=%s&endDate=%s",symbol,apikey,startDateSinceEpoch,endDateSinceEpoch)
  get_historical <- GET(call_historical)
  get__historical_result <- content(get_historical, "text")
  get_historical_json <- fromJSON(get__historical_result, flatten = TRUE)
  data<-get_historical_json[['candles']]
 
  #Convert miliseconds since epoch to real date
  data$datetime <- as.POSIXct(data$datetime/1000, origin="1970-01-01", tz="UTC")  
  weekly_data <- as.data.frame(data)
  rownames(weekly_data) <- weekly_data$datetime
  weekly_data$datetime<-NULL
  #Calculation Weekly Return
  data <- cbind(
    Price =weekly_data['close'],
    Return=CalculateReturns(weekly_data['close'], method = 'log'))  #Calculating Returns and transform into log values
  colnames(data) <- c('Price','Return')
  data<-na.omit(data)


  #Get first {windowLength} daily return
  windowLength = 500
  returns_length=length(data[[1]])
  foreLength=returns_length-500
  #Find best p and q for arma order
  # Walk a 500-week window forward one week at a time; forecast each step
  for (d in 0:foreLength) {
    weeklyReturnsSubSet = data[(1+d):(windowLength+d),]

    #Calculate arma order
    # Grid-search ARMA(p,q) up to order 5 and keep the fit with the lowest AIC
    final.aic <- Inf
    final.order <- c(0,0,0)
    for (p in 0:5) for (q in 0:5) {
      if ( p == 0 && q == 0) {
        next
      }
  
      arimaFit = tryCatch( arima(weeklyReturnsSubSet['Return'], order=c(p, 0, q)),
                       error=function( err ) FALSE,
                       warning=function( err ) FALSE )
  
      if( !is.logical( arimaFit ) ) {
        current.aic <- AIC(arimaFit)
      if (current.aic < final.aic) {
        final.aic <- current.aic
        final.order <- c(p, 0, q)
        final.arima <- arima(weeklyReturnsSubSet['Return'], order=final.order)
      }
  
      } 
      else {
      next
      }
    }
    
    #GARCH(1,1) forecasting
    # Standard GARCH(1,1) variance with the best ARMA mean found above and a
    # skewed generalized error distribution (sged) for the innovations
    sgarch_spec <- ugarchspec(variance.model = list(model="sGARCH",garchOrder = c(1, 1)),mean.model = list(armaOrder = c(final.order[1], final.order[3]),include.mean=T),distribution.model="sged")
    sgarch_fit<- tryCatch(ugarchfit(spec=sgarch_spec, data=weeklyReturnsSubSet['Return'],solver = 'hybrid'), error=function(e) e, warning=function(w) w)
    result<-0
    if(!is(sgarch_fit, "warning"))
    {
      # One-step-ahead forecast of the mean (expected next-week return)
      forecasted = ugarchforecast(sgarch_fit, n.ahead=1)
      result = forecasted@forecast$seriesFor
    }
    df <- data.frame(tail(weeklyReturnsSubSet, n=1))
    date<-row.names(df)
    current_date<-as.Date(date)
    weeklyDataId<-paste(format(current_date, "%Y%m%d"),symbol,sep="")  
    week<-date
    
  
    # Upsert: check whether this week's row already exists for the symbol
    isExistQuery<-sprintf("Select Id From dbo.WeeklyData Where Id='%s'",weeklyDataId)
    isExist<-sqlQuery(con,isExistQuery)

    open<-weekly_data[week,1]
    high<-weekly_data[week,2]
    low<-weekly_data[week,3]
    close<-weekly_data[week,4]
    volume<-weekly_data[week,5]
    if(nrow(isExist)>0)
    {
      # Row exists: refresh OHLCV and the stored GARCH forecast (sGarch_1_1)
      update_query<-sprintf("UPDATE dbo.WeeklyData SET [Week]=%s,[Open]=%f,[High]=%f,[Low]=%f,[Close]=%f,[Volume]=%f,[sGarch_1_1]=%.9f Where Id=%s"
                            ,week,open,high,low,close,volume,result[1],weeklyDataId)
      sqlQuery(con,update_query)
      print(paste(week," Updated!"))
    }
    else{
     
      
      # New week: insert OHLCV plus the forecast
      insert_query<-sprintf("INSERT INTO dbo.WeeklyData(Id,SymbolCode,[Week],[Open],[High],[Low],[Close],[Volume],sGarch_1_1) VALUES('%s','%s','%s',%f,%f,%f,%f,%f,%.9f)"
                            ,weeklyDataId,symbol,week,open,high,low,close,volume,result[1])

      sqlQuery(con,insert_query)

      # Record how far the weekly GARCH has been processed for this symbol
      update_query<-sprintf("UPDATE dbo.Symbol SET sGarchLatestUpdate='%s' Where SymbolCode='%s'",week,symbol)
      sqlQuery(con,update_query)
      
      print(paste(week,"New Created!"))
      
      
    }
  }
}

# Open the SQL Server connection and load the watchlist of symbols to process
con <- odbcDriverConnect('driver={SQL Server};server=localhost\\SQLEXPRESS;database=Investing;trusted_connection=true')
res <- sqlQuery(con, 'SELECT * FROM dbo.Symbol')

# Process every symbol, resuming from its last stored update date
for(row in 1:nrow(res)){
  code <- res[row, "SymbolCode"]
  description <- res[row, "Description"]
  s_garch_latest_update <- res[row, "sGarchLatestUpdate"]
  
  #if(!is.na(s_garch_latest_update) && s_garch_latest_update==Sys.Date()-as.difftime(1,unit="days")){
  #  next
  #}
  
  # Start from a fixed backfill date, or resume from the last processed week
  startDate="2017-12-31"
  if(!is.na(s_garch_latest_update)){
    startDate=s_garch_latest_update
  }
 
  print(paste("******************",code,"-",description," Start!**************************"))
  CalculateGarch(con,code,as.POSIXct(as.Date(startDate),format="%Y-%m-%d %H:%M:%OS"),Sys.time())
  print(paste("******************",code,"-",description," End!  **************************"))

}
odbcCloseAll()  # Close all open ODBC connections

