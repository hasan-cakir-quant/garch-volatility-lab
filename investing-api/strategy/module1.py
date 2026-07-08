from datetime import datetime,timedelta
import os
import backtrader as bt
import backtrader.indicators as btind
import pandas as pd
from data.AmeriTradeData import AmeriTradeHistoryDataService

class CustomStrategyBase(bt.Strategy):
    def notify_order(self, order):
        if order.status in [bt.Order.Submitted, bt.Order.Accepted]:
            return  # Await further notifications

        if order.status == order.Completed:
            if order.isbuy():
                buytxt = 'BUY COMPLETE, %.2f' % order.executed.price
                self.log(buytxt, order.executed.dt)
            else:
                selltxt = 'SELL COMPLETE, %.2f' % order.executed.price
                self.log(selltxt, order.executed.dt)

        elif order.status in [order.Expired, order.Canceled, order.Margin]:
            self.log('%s ,' % order.Status[order.status])
            pass  # Simply log

        # Allow new orders
        self.orderid = None
     
    def log(self, txt, dt=None):
        if self.p.printout:
            dt = dt or self.data.datetime[0]
            dt = bt.num2date(dt)
            print('%s, %s' % (dt.isoformat(), txt))

    

    def notify_trade(self, trade):
        if trade.isclosed:
            self.log('TRADE PROFIT, GROSS %.2f, NET %.2f' %
                     (trade.pnl, trade.pnlcomm))

        elif trade.justopened:
            self.log('TRADE OPENED, SIZE %2d' % trade.size)

class RSIStrategy(CustomStrategyBase):
    params = (
        ('period', 14),
        ('upper_bound', 70),
        ('lower_bound', 30),
        ('printout',False)
    )

    def __init__(self):
        # To control operation entries
        self.orderid = None
        self.rsi = btind.RSI_Wilder(self.data.close, period=self.p.period)
   
    def next(self):
        if self.orderid:
            return
        #Sell when price reach upper bound of RSI
        if self.position.size:
             if self.rsi > self.p.upper_bound:
                self.log('CLOSE SHORT , %.2f' % self.data.close[0])
                self.sell(size=self.position.size)

        #Buy when price reach lower bound of RSI
        elif self.rsi < self.p.lower_bound:
            size = int(self.broker.get_cash() / self.data)
            self.log('BUY CREATE , %.2f' % self.data.close[0])
            self.buy(size=size)

if __name__ == "__main__":
    fromdate = datetime(2021, 4, 28)
    todate = datetime.utcnow()+ timedelta(days=1)
    #Fetching data from AmeriTrade
    HistoricalDataService = AmeriTradeHistoryDataService(os.environ.get("TDA_API_KEY"))
    data = HistoricalDataService.GetHistoricalData("PINS","minute",1,"day",3)

    print(data.tail())
    #Backtesting engine
    cerebro = bt.Cerebro()
    cerebro.addstrategy(RSIStrategy,printout=True,lower_bound=35,upper_bound=65)
    cerebro.broker.setcash(100000)
    
    #Feeding strategy with data
    backtestData= bt.feeds.PandasData(dataname=data)
    cerebro.adddata(backtestData)

    #Running Backtest
    cerebro.run()
    cerebro.plot()
