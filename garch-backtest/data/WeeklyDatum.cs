using System;
using System.Collections.Generic;

#nullable disable

namespace GarchBacktest.Data
{
    // Entity for the "WeeklyData" table: one weekly bar per symbol (OHLC prices, volume)
    // plus the GARCH(1,1) signal used to drive the backtest's buy/sell decisions.
    public partial class WeeklyDatum
    {
        public string Id { get; set; }
        public string SymbolCode { get; set; }
        public DateTime Week { get; set; }
        public double Open { get; set; }
        public double High { get; set; }
        public double Low { get; set; }
        public double Close { get; set; }
        public double? AdjClose { get; set; }
        public double? Volume { get; set; }
        // GARCH(1,1) signal for the week (column "sGarch_1_1"): positive = expected up move, negative = expected down move.
        public double SGarch11 { get; set; }

        // Navigation property back to the owning symbol (FK: SymbolCode).
        public virtual Symbol SymbolCodeNavigation { get; set; }
    }
}
