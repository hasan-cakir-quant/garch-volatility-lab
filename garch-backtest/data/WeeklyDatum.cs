using System;
using System.Collections.Generic;

#nullable disable

namespace GarchBacktest.Data
{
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
        public double SGarch11 { get; set; }

        public virtual Symbol SymbolCodeNavigation { get; set; }
    }
}
