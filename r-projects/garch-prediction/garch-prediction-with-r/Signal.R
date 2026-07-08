# Signal.R
# Generates a fresh daily trading signal for each symbol: pulls the latest
# quote (TD Ameritrade) plus ~2 years of Yahoo history, fits a GARCH(1,1)
# model, and collects each symbol's one-step-ahead forecast into final_xts,
# which is written to a CSV (rather than the database).

require("httr")
require("jsonlite")
library(xts)
library(zoo)
library(quantmod)
library(tseries)
library(forecast)
library(rugarch)
library(RODBC)

CalculateGarch<-function(symbol,yahoo_symbol,final_xts){
  apikey <- Sys.getenv("TDA_API_KEY")  # set via environment variable, e.g. Sys.setenv(TDA_API_KEY = "...")
  now<-Sys.Date()
  
  #Get Last Price
  # Real-time quote endpoint; extract the current last traded price
  call_tick <- sprintf("https://api.tdameritrade.com/v1/marketdata/%s/quotes?apikey=%s",symbol,apikey)
  get_tick <- GET(call_tick)
  get_tick_result <- content(get_tick, "text")
  get_tick_json <- fromJSON(get_tick_result, flatten = TRUE)
  lastPrice<-get_tick_json[[symbol]]$lastPrice

  #Get History Data
  # Pull ~2 years (730 days) of daily prices from Yahoo Finance
  ffrom<-as.Date(now) - as.difftime(730,unit="days")
  getSymbols(yahoo_symbol,src="yahoo",from=ffrom,to=now)
  data<-get(yahoo_symbol)
  stock_prices<-na.omit(data, na.action = "omit", fill = NULL)
  
  #Bind Last Price to Historical Data
  # Append today's live price as an extra row so the forecast uses it as Close
  matrix<-matrix(c(0,0,0,lastPrice,0,0),nrow=1,ncol=6,byrow = TRUE,dimnames=list(c(paste(now)),c("Open","High","Love","Close","Volume","Adjusted")))
  xts<-as.xts(matrix,order.by = now)
  stock_prices_with_tick<-rbind(stock_prices,xts)
  print(tail(stock_prices_with_tick))

  #Daily Return Calculation
  # Log returns; the first (undefined) return is set to 0
  returns = diff(log(Cl(stock_prices_with_tick)))
  returns[as.character(head(index(Cl(stock_prices_with_tick)),1))] = 0
  
  
  
  #Get first {windowLength} daily return
  windowLength = 500
  returns_length=length(returns)
  first=returns_length-500
  dailyReturnsSubSet = returns[first:returns_length]

  #Calculate arma order
  # Grid-search ARMA(p,q) up to order 5, keeping the lowest-AIC fit as the mean
  final.aic <- Inf
  final.order <- c(0,0,0)
  for (p in 0:5) for (q in 0:5) {
    if ( p == 0 && q == 0) {
      next
    }
    
    arimaFit = tryCatch( arima(dailyReturnsSubSet, order=c(p, 0, q)),
                         error=function( err ) FALSE,
                         warning=function( err ) FALSE )
    
    if( !is.logical( arimaFit ) ) {
      current.aic <- AIC(arimaFit)
      if (current.aic < final.aic) {
        final.aic <- current.aic
        final.order <- c(p, 0, q)
        final.arima <- arima(dailyReturnsSubSet, order=final.order)
      }
    } else {
      next
    }
  }
  # Add result columns to today's row; only sGarch is currently computed below
  xts$symbol<-symbol
  xts$sGarchResult<-0
  xts$eGarchResult<-0
  xts$fGarchResult<-0
  xts$iGarchResult<-0

  xts[now,7]=symbol
  #BAD NEWS
  #eGarch(1,1)
  #egarch11_spec <- ugarchspec(variance.model = list(model="eGARCH",garchOrder = c(1, 1)),mean.model = list(armaOrder = c(final.order[1], final.order[3]),include.mean=T),distribution.model="sged")
  #egarch11_fit<- tryCatch(ugarchfit(spec=egarch11_spec, data=dailyReturnsSubSet,solver = 'hybrid'), error=function(e) e, warning=function(w) w)
  
  #if(!is(egarch11_fit, "warning")) 
  #{
  #  forecasted = ugarchforecast(egarch11_fit, n.ahead=1)
  #  result = forecasted@forecast$seriesFor
  #  xts[now,9]=result[1]
    #eGarchResult=result[1]
  #}
  
  #sGarch(1,1)
  # Standard GARCH(1,1) with the chosen ARMA mean and skewed-GED innovations
  sgarch11_spec <- ugarchspec(variance.model = list(model="sGARCH",garchOrder = c(1, 1)),mean.model = list(armaOrder = c(final.order[1], final.order[3]),include.mean=T),distribution.model="sged")
  sgarch11_fit<- tryCatch(ugarchfit(spec=sgarch11_spec, data=dailyReturnsSubSet,solver = 'hybrid'), error=function(e) e, warning=function(w) w)
  if(!is(sgarch11_fit, "warning"))
  {
    # One-step-ahead forecasted return -> stored in the sGarchResult column
    forecasted = ugarchforecast(sgarch11_fit, n.ahead=1)
    result = forecasted@forecast$seriesFor
    xts[now,8]=result[1]
  }
  #fGarch(1,1)
  #fgarch11_spec <- ugarchspec(variance.model = list(model="fGARCH", garchOrder = c(1, 1),submodel = "APARCH"),mean.model = list(armaOrder = c(final.order[1], final.order[3]),include.mean=T),distribution.model="sged")
  #fgarch11_fit<- tryCatch(ugarchfit(spec=fgarch11_spec, data=dailyReturnsSubSet,solver = 'hybrid'), error=function(e) e, warning=function(w) w)
  #if(!is(fgarch11_fit, "warning")) 
  #{
  #  forecasted = ugarchforecast(fgarch11_fit, n.ahead=1)
  #  result = forecasted@forecast$seriesFor
  #  xts[now,10]=result[1]
  #}
  
  #iGarch(1,1)
  #igarch11_spec <- ugarchspec(variance.model = list(model="iGARCH",garchOrder = c(1, 1)),mean.model = list(armaOrder = c(final.order[1], final.order[3]),include.mean=T),distribution.model="sged")
  #igarch11_fit<- tryCatch(ugarchfit(spec=igarch11_spec, data=dailyReturnsSubSet,solver = 'hybrid'), error=function(e) e, warning=function(w) w)
  #if(!is(igarch11_fit, "warning")) 
  #{
  #  forecasted = ugarchforecast(igarch11_fit, n.ahead=1)
  #  result = forecasted@forecast$seriesFor
  #  xts[now,11]=result[1]
  #}
  
  # Accumulate this symbol's result row into the running results table
  final_xts<-rbind(final_xts,xts)
  return(final_xts)

}

# Load the symbol watchlist from the database (used only for the symbol list)
con <- odbcDriverConnect('driver={SQL Server};server=localhost\\SQLEXPRESS;database=Investing;trusted_connection=true')
res <- sqlQuery(con, 'SELECT * FROM dbo.Symbol')

# Seed row so the results xts has the right columns before symbols are appended
initial<-matrix(c(0,0,0,0,0,0,"",0,0,0,0),nrow=1,ncol=11,byrow = TRUE,dimnames=list(c(paste(Sys.Date())),c("Open","High","Love","Close","Volume","Adjusted","symbol","sGarchResult","eGarchResult","fGarchResult","iGarchResult")))
final_xts<-as.xts(initial)

for(row in 1:nrow(res)){
  code <- res[row, "SymbolCode"]
  yahoo_symbol <- res[row, "YahooCode"]
  description <- res[row, "Description"]
  # Skip symbols known to break the fetch/fit (e.g. missing Yahoo data)
  if(code!="RDSa" && code!="ZM")
  {
  print(paste("******************",description,"Start!**************************"))
  final_xts<-CalculateGarch(code,yahoo_symbol,final_xts)
  print(paste("******************",description,"End!  **************************"))
  }
  
}
odbcCloseAll()  # Close all open ODBC connections
# Export the collected per-symbol forecasts for downstream signal use
write.csv(as.data.frame(final_xts), file="final_xts_16Nov.csv", row.names=TRUE)