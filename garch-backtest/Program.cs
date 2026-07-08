// Entry point for the GARCH backtest console app.
// Simulates a simple buy/sell trading strategy driven by a GARCH(1,1) volatility/return
// signal (SGarch11) over historical weekly price data, and prints each trade to the console.
using GarchBacktest.Data;
using GarchBacktest.Models;
using System;
using System.Linq;

namespace GarchBacktest
{
    class Program
    {
        private static InvestingContext context= new InvestingContext();
        // Number of consecutive positive-signal weeks required before opening a position.
        private static int buySignal = 1;
        // Number of consecutive negative-signal weeks required before closing a position.
        private static int sellSignal = 1;
        // Stop-loss fraction of the buy price (0.97 = exit if price drops 3%). Currently unused.
        private static double stopLoss = 0.97;
        static void Main(string[] args)
        {
            // Seed one paper-trading portfolio (starting with 1000 cash) per symbol that has a GARCH signal.
            var investments = context.Symbols.Where(p => p.SGarchLatestUpdate != null).Select(p => new Investment {
                Cash=1000,
                IsInvested=false,
                Symbol=p.SymbolCode
            });
            var weeklyData = context.WeeklyData.ToList();
            // Running counts of consecutive positive / negative signal weeks (reset when the sign flips).
            int increaseCount = 0;
            int decreaseCount = 0;
            foreach (var inv in investments)
            {
                Console.WriteLine($"##{inv.Symbol} Transactions##");
                // Replay this symbol's weekly bars in order, one signal decision per week.
                var investmentWeeklyData = weeklyData.Where(p => p.SymbolCode == inv.Symbol);
                foreach(var data in investmentWeeklyData)
                {
                    // Positive GARCH signal: forecast favors an up move; count the streak, clear the down streak.
                    if (data.SGarch11 > 0)
                    {
                        increaseCount++;
                        decreaseCount = 0;
                    }
                    // Negative GARCH signal: forecast favors a down move; count the streak, clear the up streak.
                    if (data.SGarch11 < 0)
                    {
                        decreaseCount++;
                        increaseCount = 0;
                    }

                    // BUY: enough consecutive up-signal weeks and not already holding a position.
                    if(increaseCount==buySignal && !inv.IsInvested)
                    {
                        // Spend available cash on as many whole shares as possible at the weekly close.
                        inv.InvestedAmount = (int)(inv.Cash / data.Close);
                        inv.Cash = inv.Cash - inv.InvestedAmount * data.Close;
                        inv.LastBoughtPrice = data.Close;
                        inv.IsInvested = true;
                        Console.WriteLine($"=>{data.Week.ToString("dd MMM yyyy ddd")}: {inv.Symbol}|BUY |Amount:{inv.InvestedAmount}|Price:{data.Close}|Cash={Math.Round(inv.Cash)}|Balance={Math.Round(inv.Balance)}");
                        increaseCount = 0;
                    }

                    // SELL: enough consecutive down-signal weeks while holding; liquidate the whole position.
                    if(decreaseCount==sellSignal && inv.IsInvested)
                    {

                        inv.Cash = inv.Cash+inv.InvestedAmount * data.Close;
                        inv.LastBoughtPrice = null;
                        inv.IsInvested = false;
                        Console.WriteLine($"<={data.Week.ToString("dd MMM yyyy ddd")}: {inv.Symbol}|SOLD|Amount:{inv.InvestedAmount}|Price:{data.Close}|Cash={Math.Round(inv.Cash)}|Balance={Math.Round(inv.Balance)}");
                        inv.InvestedAmount = 0;
                        decreaseCount = 0;
                    }
                   

                }
            }


          
            Console.ReadLine();
        }
    }
}
