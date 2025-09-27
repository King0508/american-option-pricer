import math
import numpy as np
import pytest

from lattice_option.lattice import price_european_binomial, price_american_binomial

def black_scholes_call(S, K, r, q, sigma, T):
    # closed-form for validation
    from math import log, sqrt, exp
    from mpmath import erfc
    # normal CDF via erfc
    def norm_cdf(x): return 0.5 * erfc(-x / math.sqrt(2))
    d1 = (math.log(S/K) + (r - q + 0.5*sigma**2)*T) / (sigma*math.sqrt(T))
    d2 = d1 - sigma*math.sqrt(T)
    return S*math.exp(-q*T)*norm_cdf(d1) - K*math.exp(-r*T)*norm_cdf(d2)

def test_convergence_to_bs_call():
    S,K,r,q,sigma,T = 100,100,0.02,0.0,0.2,1.0
    # European price via binomial should converge to BS as N grows
    bs = black_scholes_call(S,K,r,q,sigma,T)
    n_small = price_european_binomial(S,K,r,q,sigma,T,200,"call")
    n_big   = price_european_binomial(S,K,r,q,sigma,T,1500,"call")
    assert abs(n_big - bs) < abs(n_small - bs)  # convergence
    assert abs(n_big - bs) < 0.25               # loose tolerance

def test_american_put_ge_european_put():
    S,K,r,q,sigma,T = 50,52,0.03,0.0,0.25,1.0
    N = 800
    amer = price_american_binomial(S,K,r,q,sigma,T,N,"put")
    euro = price_european_binomial(S,K,r,q,sigma,T,N,"put")
    assert amer + 1e-9 >= euro

def test_dividend_effect_on_call():
    # Cash dividend should increase early-exercise incentive for calls
    S,K,r,q,sigma,T = 100,95,0.02,0.0,0.2,1.0
    N=600
    no_div = price_american_binomial(S,K,r,q,sigma,T,N,"call", cash_divs=None)
    with_div = price_american_binomial(S,K,r,q,sigma,T,N,"call", cash_divs=[(0.5, 2.0)])
    # Typically the call value drops with a cash dividend
    assert with_div <= no_div + 1e-8
