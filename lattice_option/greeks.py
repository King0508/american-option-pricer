from .lattice import price_american_binomial
from math import isfinite

def greeks(S0, K, r, q, sigma, T, N, kind="put", cash_divs=None, eps_v=1e-4, ds=1e-3):
    base = price_american_binomial(S0, K, r, q, sigma, T, N, kind, cash_divs)
    up = price_american_binomial(S0*(1+ds), K, r, q, sigma, T, N, kind, cash_divs)
    dn = price_american_binomial(S0*(1-ds), K, r, q, sigma, T, N, kind, cash_divs)
    delta = (up - dn) / (2*S0*ds)
    gamma = (up - 2*base + dn) / ((S0*ds)**2)

    upv = price_american_binomial(S0, K, r, q, sigma*(1+eps_v), T, N, kind, cash_divs)
    vega = (upv - base) / (sigma*eps_v)

    # crude theta via small reduction in T (avoid negative T)
    small = min(1e-4, 0.1*T) if T > 0 else 1e-4
    th = (price_american_binomial(S0, K, r, q, sigma, max(1e-6, T - small), N, kind, cash_divs) - base) / (-small)
    return dict(price=base, delta=delta, gamma=gamma, vega=vega, theta=th)
