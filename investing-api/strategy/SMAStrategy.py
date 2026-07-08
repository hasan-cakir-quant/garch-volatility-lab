"""SMA crossover backtest: for every symbol tied to a strategy in the SQL
Server database, runs a fast/slow moving-average crossover strategy over weekly
data and stores the resulting portfolio profit rate in the StrategyResult table."""
from datetime import datetime,timedelta
import backtrader as bt
import backtrader.indicators as btind
import statistics
import pyodbc
import pandas as pd
from data.AmeriTradeData import AmeriTradeHistoryDataService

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
    queue = []
    params = (
        # period for the fast Moving Average
        ('fast', 10),
        # period for the slow moving average
        ('slow', 30),
        # moving average to use
        ('_movav', btind.MovAv.SMA)
      
    )

    def __init__(self):
        sma_fast = self.p._movav(period=self.p.fast)
        sma_slow = self.p._movav(period=self.p.slow)

        # CrossOver is +1 when fast crosses above slow, -1 when it crosses below
        self.buysig = btind.CrossOver(sma_fast, sma_slow)

    def next(self):
        # Sell on a downward cross while long; buy (all-in) on an upward cross
        if self.position.size:
            if self.buysig < 0:
                self.sell(size=self.position.size)

        elif self.buysig > 0:
            size = int(self.broker.get_cash() / self.data)
            self.buy(size=size)
            #self.buy()

fromdate = datetime(2015, 1, 1)
todate = datetime.utcnow()
HistoricalDataService = AmeriTradeHistoryDataService()


strategy="KHAYYAM"
strategyResultDescription="From 2015 to Today"


# Connect to the local SQL Server instance holding symbols and results
conn = pyodbc.connect('Driver={SQL Server};'
                      'Server=localhost\SQLEXPRESS;'
                      'Database=Investing;'
                      'Trusted_Connection=yes;')
# Pull every symbol assigned to this strategy in the SymbolStrategy mapping
symbols=pd.read_sql_query("Select SymbolCode,Description,Sector,Industry from Symbol Where SymbolCode in (Select SymbolCode From SymbolStrategy Where StrategyId='"+strategy+"')", conn)
cursor = conn.cursor()
# Backtest each symbol independently and persist its profit rate
for index, row in symbols.iterrows():
    try:
        symbol=row['SymbolCode']
        description=row['Description']
        print(row['SymbolCode'])
        cerebro = bt.Cerebro()
        cerebro.addstrategy(MA_CrossOver)
        data = HistoricalDataService.GetHistoricalData(symbol,"year","weekly",1,fromdate,todate)
        data0 = bt.feeds.PandasData(dataname=data)

        cerebro.broker.setcash(100000)
        cerebro.adddata(data0)
        initial_portfolio_value=cerebro.broker.getvalue();
        cerebro.run()
        final_portfolio_value = cerebro.broker.getvalue()
        # Profit rate = final / initial portfolio value (1.0 means break-even)
        profit_rate=final_portfolio_value/initial_portfolio_value
        #Print out the final result
        print('Final Portfolio Value: {}'.format(profit_rate))
        insert_values=["'"+symbol+"'","'"+strategy+"'","'"+strategyResultDescription+"'",profit_rate]
        # Upsert (insert or update) the result row keyed by symbol/strategy/description
        query=('MERGE INTO {table_name} as Target '
                'USING (SELECT * FROM '
                '(VALUES ({vals})) '
                'AS s ({a}, {b},{c},{d}) '
                ') AS Source '
                'ON Target.{a}=Source.{a} and Target.{b}=Source.{b} and Target.{c}=Source.{c}'
                ' WHEN NOT MATCHED THEN '
                'INSERT ({a}, {b},{c},{d}) VALUES (Source.{a}, Source.{b}, Source.{c},Source.{d}) '
                'WHEN MATCHED THEN '
                'UPDATE SET {a}=Source.{a}, {b}=Source.{b},{c}=Source.{c},{d}=Source.{d};'
                .format(table_name="StrategyResult",
                        vals=','.join([str(i) for i in insert_values]),
                        k='StrategyResultId',
                        a='SymbolCode',
                        b='StrategyId',
                        c='Description',
                        d='PortfolioProfitRate'))
        #print(query)
        # Do the insert
        cursor.execute(query)
        #commit the transaction
        conn.commit()
    except Exception as e: print(e)






