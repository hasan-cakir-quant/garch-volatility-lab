using System;
using System.Collections.Generic;

#nullable disable

namespace GarchBacktest.Data
{
    // Entity for the "Symbol" table: a tradable instrument (ticker) and its descriptive metadata,
    // with a one-to-many link to its weekly price/signal history.
    public partial class Symbol
    {
        public Symbol()
        {
            WeeklyData = new HashSet<WeeklyDatum>();
        }

        public string SymbolCode { get; set; }
        public string Description { get; set; }
        public string Market { get; set; }
        public string Sector { get; set; }
        public string Industry { get; set; }
        // Timestamp of the last GARCH signal refresh; null means no signal has been computed for this symbol.
        public DateTime? SGarchLatestUpdate { get; set; }

        // Navigation property: this symbol's weekly bars (populated via the FK on WeeklyDatum).
        public virtual ICollection<WeeklyDatum> WeeklyData { get; set; }
    }
}
