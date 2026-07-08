"""Backtrader backtest driven by a pre-computed GARCH(1,1) signal: pulls weekly
OHLCV data plus an sGarch_1_1 signal column from SQL Server and trades long
whenever the signal is positive."""
from __future__ import (absolute_import, division, print_function,
                        unicode_literals)


import backtrader as bt
import backtrader.indicators as btind
from backtrader.feeds import PandasData
from datetime import datetime,timedelta
import pandas as pd
class GenericCSV_Signal(PandasData):
    """Backtrader data feed that adds an extra 'signal' line (the GARCH signal)
    on top of the standard OHLCV columns."""

    # Add a 'pe' line to the inherited ones from the base class
    lines = ('signal',)

    # openinterest in GenericCSVData has index 7 ... add 1
    # add the parameter to the parameters inherited from the base class
    params = (('signal', 6),)
class MA_CrossOver(bt.Strategy):
    '''This is a long-only strategy which operates on a moving average cross
    Note:
      - Although the default
    Buy Logic:
      - No position is open on the data
      - The ``fast`` moving averagecrosses over the ``slow`` strategy to the
        upside.
    Sell Logic:
      - A position exists on the data
      - The ``fast`` moving average crosses over the ``slow`` strategy to the
        downside
    Order Execution Type:
      - Market
    '''
    alias = ('SMA_CrossOver',)

    params = (
        # period for the fast Moving Average
        ('fast', 10),
        # period for the slow moving average
        ('slow', 30),
        # moving average to use
        ('_movav', btind.MovAv.SMA)
    )
    def log(self, txt, dt=None):
        ''' Logging function fot this strategy'''
        dt = dt or self.data.datetime[0]
        if isinstance(dt, float):
            dt = bt.num2date(dt)
        print('%s, %s' % (dt.isoformat(), txt))
    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            # Buy/Sell order submitted/accepted to/by broker - Nothing to do
            self.log('ORDER ACCEPTED/SUBMITTED', dt=order.created.dt)
            self.order = order
            return

        if order.status in [order.Expired]:
            self.log('BUY EXPIRED')

        elif order.status in [order.Completed]:
            if order.isbuy():
                self.log(
                    'BUY EXECUTED, Price: %.2f, Cost: %.2f, Comm %.2f' %
                    (order.executed.price,
                     order.executed.value,
                     order.executed.comm))

            else:  # Sell
                self.log('SELL EXECUTED, Price: %.2f, Cost: %.2f, Comm %.2f' %
                         (order.executed.price,
                          order.executed.value,
                          order.executed.comm))
    def __init__(self):
        #sma_fast = self.p._movav(period=self.p.fast)
        #sma_slow = self.p._movav(period=self.p.slow)

        # Long entry signal: true whenever the GARCH signal line is positive
        self.buysig = self.data.signal>0

    def next(self):
        # If already in the market, exit once the signal turns non-positive;
        # otherwise open a long position sized to available cash.
        if self.position.size:
            if self.buysig < 1:
                self.sell(size=self.position.size)
                self.log('SELL CREATE, exectype Market, price %.2f' %
                         self.data.close[0])

        elif self.buysig > 0:
            size = int(self.broker.get_cash() / self.data)
            self.buy(size=size)
            self.log('BUY CREATE, exectype Market, price %.2f' %
                         self.data.close[0])
           


cerebro = bt.Cerebro()
cerebro.addstrategy(MA_CrossOver)

from data.AmeriTradeData import AmeriTradeHistoryDataService
import pyodbc
# Connect to the local SQL Server instance holding the weekly data + signals
conn = pyodbc.connect('Driver={SQL Server};'
                      'Server=localhost\SQLEXPRESS;'
                      'Database=Investing;'
                      'Trusted_Connection=yes;')
df = pd.read_sql_query("SELECT [Week],[Open],[High],[Low],[Close],[Volume],[sGarch_1_1] FROM WeeklyData Where SymbolCode='CFFN'", conn,parse_dates=True)
df['Week'] = pd.to_datetime(df['Week'])
# Rename DB columns to the lowercase names backtrader expects (+ 'signal')
data_new = df.rename(columns={'Open': 'open','High':'high','Low': 'low','Close':'close','Volume':'volume','Week':'datetime','sGarch_1_1':'signal'})
#data_new=data_new.set_index('datetime')
#print(data_new.head())
data0 = GenericCSV_Signal(dataname=data_new,datetime=0,
    high=1,
    low=2,
    open=3,
    close=4,
    volume=5,
    signal=6)
#data1 = bt.feeds.PandasData(dataname=data0)
cerebro.broker.setcash(1000)
cerebro.adddata(data0)
cerebro.run()
cerebro.plot()
