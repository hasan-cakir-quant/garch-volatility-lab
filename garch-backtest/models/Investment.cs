using System;
using System.Collections.Generic;
using System.Text;

namespace GarchBacktest.Models
{
    public class Investment
    {
        public string Symbol { get; set; }

        public double Cash { get; set; }

        public double Balance
        {
            get
            {
                return IsInvested? Cash + InvestedAmount * LastBoughtPrice.Value:Cash;
            }
        }

        public bool IsInvested { get; set; }

        public double? LastBoughtPrice { get; set; }

        public int InvestedAmount { get; set; }
    }
}
