using System;
using System.Collections.Generic;
using System.Text;

namespace GarchBacktest.Models
{
    // Domain model tracking a single symbol's simulated portfolio state during the backtest:
    // uninvested cash, whether a position is open, and the size/price of that position.
    public class Investment
    {
        public string Symbol { get; set; }

        public double Cash { get; set; }

        // Total portfolio value: cash plus the current position marked at the last buy price
        // (falls back to cash-only when no position is held). Note: valued at buy price, not current market price.
        public double Balance
        {
            get
            {
                return IsInvested? Cash + InvestedAmount * LastBoughtPrice.Value:Cash;
            }
        }

        public bool IsInvested { get; set; }

        // Price at which the currently held position was bought; null when not invested.
        public double? LastBoughtPrice { get; set; }

        // Number of shares currently held.
        public int InvestedAmount { get; set; }
    }
}
