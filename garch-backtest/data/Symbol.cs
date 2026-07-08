using System;
using System.Collections.Generic;

#nullable disable

namespace GarchBacktest.Data
{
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
        public DateTime? SGarchLatestUpdate { get; set; }

        public virtual ICollection<WeeklyDatum> WeeklyData { get; set; }
    }
}
