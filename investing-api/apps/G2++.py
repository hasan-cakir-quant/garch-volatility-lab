"""QuantLib G2++ two-factor interest-rate model demo: builds a flat yield
term structure, calibrates the G2 model to a grid of swaption volatilities,
and prints the fitted parameters plus a calibration error report."""
import QuantLib as ql
from collections import namedtuple
import math

# Valuation ("today") and settlement dates for the pricing environment
today = ql.Date(27, ql.December, 2011);
settlement= ql.Date(31, ql.December, 2011);
ql.Settings.instance().evaluationDate = today;
term_structure = ql.YieldTermStructureHandle(
    ql.FlatForward(settlement,0.04875825,ql.Actual365Fixed())
    )
index = ql.Euribor1Y(term_structure)
print(index)
# Each calibration instrument is a swaption keyed by option expiry (start),
# underlying swap tenor (length) and its quoted Black volatility.
CalibrationData = namedtuple("CalibrationData",
                             "start, length, volatility")
data = [CalibrationData(1, 1, 0.596), CalibrationData(1, 2, 0.49),CalibrationData(1, 5, 0.439),CalibrationData(1, 7, 0.405),
        CalibrationData(1, 10, 0.392),
        CalibrationData(2, 1, 0.594),
        CalibrationData(2, 2, 0.467),
        CalibrationData(2, 5, 0.388),
        CalibrationData(2, 7, 0.365),
        CalibrationData(5, 10, 0.352),
        CalibrationData(5, 1, 0.345),
        CalibrationData(5, 2, 0.314),
        CalibrationData(5, 5, 0.293),
        CalibrationData(5, 7, 0.285),
        CalibrationData(5, 10, 0.281),
        CalibrationData(7, 1, 0.294),
        CalibrationData(7, 2, 0.279),
        CalibrationData(7, 5, 0.261),
        CalibrationData(7, 7, 0.259),
        CalibrationData(7, 10, 0.266),
        CalibrationData(10, 1, 0.247),
        CalibrationData(10, 2, 0.243),
        CalibrationData(10, 5, 0.243),
        CalibrationData(10, 7, 0.25),
        CalibrationData(10, 10, 0.265),
        CalibrationData(15, 1, 0.258),
        CalibrationData(15, 2, 0.264),
        CalibrationData(15, 5, 0.28),
        CalibrationData(15, 7, 0.29),
        CalibrationData(15, 10, 0.305),
        CalibrationData(20, 1, 0.316),
        CalibrationData(20, 2, 0.321),
        CalibrationData(20, 5, 0.331),
        CalibrationData(20, 7, 0.338),
        CalibrationData(20, 10, 0.34)
        ]

def create_swaption_helpers(data, index, term_structure, engine):
    """Build a list of QuantLib SwaptionHelper calibration instruments, one per
    CalibrationData row, each wired to the given pricing engine."""
    swaptions = []
    fixed_leg_tenor = ql.Period(1, ql.Years)
    fixed_leg_daycounter = ql.Actual360()
    floating_leg_daycounter = ql.Actual360()
    for d in data:
        vol_handle = ql.QuoteHandle(ql.SimpleQuote(d.volatility))
        helper = ql.SwaptionHelper(ql.Period(d.start, ql.Years),
                                   ql.Period(d.length, ql.Years),
                                   vol_handle,
                                   index,
                                   fixed_leg_tenor,
                                   fixed_leg_daycounter,
                                   floating_leg_daycounter,
                                   term_structure
                                   )
        helper.setPricingEngine(engine)
        swaptions.append(helper)
    return swaptions 
def calibration_report(swaptions, data):
    """Print a table comparing model vs. market swaption prices/vols and report
    the cumulative RMS relative error of the calibration."""
    print("-"*82)
    print ("%15s %15s %15s %15s %15s" % \
    ("Model Price", "Market Price", "Implied Vol", "Market Vol", "Rel Error"))
    print("-"*82)
    cum_err = 0.0
    for i, s in enumerate(swaptions):
        model_price = s.modelValue()
        market_vol = data[i].volatility
        black_price = s.blackPrice(market_vol)
        # Relative price error of the model vs. the Black market price
        rel_error = model_price/black_price - 1.0
        implied_vol = s.impliedVolatility(model_price,
                                          1e-5, 50, 0.0, 0.50)
        # Relative vol error; squared and accumulated for the RMS figure below
        rel_error2 = implied_vol/market_vol-1.0
        cum_err += rel_error2*rel_error2
        
        print ("%15.5f %15.5f %15.5f %15.5f %15.5f" % \
        (model_price, black_price, implied_vol, market_vol, rel_error))
    print ("-"*82)
    print ("Cumulative Error : %15.5f" % math.sqrt(cum_err))



# G2 (two-factor additive Gaussian) short-rate model priced on a trinomial tree
model = ql.G2(term_structure);
engine = ql.TreeSwaptionEngine(model, 25)
swaptions = create_swaption_helpers(data, index, term_structure, engine)

# Calibrate the model parameters to the swaption grid via Levenberg-Marquardt
optimization_method = ql.LevenbergMarquardt(1.0e-8,1.0e-8,1.0e-8)
end_criteria = ql.EndCriteria(1000, 100, 1e-6, 1e-8, 1e-8)
model.calibrate(swaptions, optimization_method, end_criteria)

# G2++ parameters: mean-reversions (a,b), vols (sigma,eta) and correlation (rho)
a, sigma, b, eta, rho = model.params()

print("a = %6.5f, sigma = %6.5f, b = %6.5f, eta = %6.5f, rho = %6.5f " % (a, sigma, b, eta, rho))

