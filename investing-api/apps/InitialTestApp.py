from data.ReadCSV import ReadCSV
from initial_test.SharpeRatio import SharpeRatio
csv=ReadCSV("data/THYAO Historical Data.csv")  # replace with the path to your CSV file
stock_data=csv.GetContent(parsedates=['Date'])

sharpeRatio=SharpeRatio('Price',0.04,252,stock_data,'Date')
print(sharpeRatio.Calculate())