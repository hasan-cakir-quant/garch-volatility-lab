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

        self.buysig = btind.CrossOver(sma_fast, sma_slow)

    def next(self):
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


conn = pyodbc.connect('Driver={SQL Server};'
                      'Server=localhost\SQLEXPRESS;'
                      'Database=Investing;'
                      'Trusted_Connection=yes;')
symbols=pd.read_sql_query("Select SymbolCode,Description,Sector,Industry from Symbol Where SymbolCode in (Select SymbolCode From SymbolStrategy Where StrategyId='"+strategy+"')", conn)
cursor = conn.cursor()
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
        profit_rate=final_portfolio_value/initial_portfolio_value
        #Print out the final result
        print('Final Portfolio Value: {}'.format(profit_rate))
        insert_values=["'"+symbol+"'","'"+strategy+"'","'"+strategyResultDescription+"'",profit_rate]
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






