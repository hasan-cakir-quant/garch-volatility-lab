using GarchBacktest.Data;
using GarchBacktest.Models;
using System;
using System.Linq;

namespace GarchBacktest
{
    class Program
    {
        private static InvestingContext context= new InvestingContext();
        private static int buySignal = 1;
        private static int sellSignal = 1;
        private static double stopLoss = 0.97;
        static void Main(string[] args)
        {
            var investments = context.Symbols.Where(p => p.SGarchLatestUpdate != null).Select(p => new Investment { 
                Cash=1000,
                IsInvested=false,
                Symbol=p.SymbolCode
            });
            var weeklyData = context.WeeklyData.ToList();
            int increaseCount = 0;
            int decreaseCount = 0;
            foreach (var inv in investments)
            {
                Console.WriteLine($"##{inv.Symbol} Transactions##");
                var investmentWeeklyData = weeklyData.Where(p => p.SymbolCode == inv.Symbol);
                foreach(var data in investmentWeeklyData)
                {
                    if (data.SGarch11 > 0)
                    {
                        increaseCount++;
                        decreaseCount = 0;
                    }
                    if (data.SGarch11 < 0)
                    {
                        decreaseCount++;
                        increaseCount = 0;
                    }

                    if(increaseCount==buySignal && !inv.IsInvested)
                    {
                        inv.InvestedAmount = (int)(inv.Cash / data.Close);
                        inv.Cash = inv.Cash - inv.InvestedAmount * data.Close;
                        inv.LastBoughtPrice = data.Close;
                        inv.IsInvested = true;
                        Console.WriteLine($"=>{data.Week.ToString("dd MMM yyyy ddd")}: {inv.Symbol}|BUY |Amount:{inv.InvestedAmount}|Price:{data.Close}|Cash={Math.Round(inv.Cash)}|Balance={Math.Round(inv.Balance)}");
                        increaseCount = 0;
                    }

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
