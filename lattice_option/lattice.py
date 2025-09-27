from math import exp, sqrt

def _crr_params(sigma, dt):
    u = exp(sigma * sqrt(dt))
    d = 1.0 / u
    return u, d

def price_european_binomial(S0, K, r, q, sigma, T, N, kind="call"):
    """European option via CRR binomial.
    kind: 'call' or 'put'
    q is a continuous dividend yield; use cash_divs in American if you need discrete cash dividends.
    """
    if N <= 0: 
        raise ValueError("N must be positive")
    dt = T / N
    u, d = _crr_params(sigma, dt)
    disc = exp(-r * dt)
    p = (exp((r - q) * dt) - d) / (u - d)
    # terminal prices
    S = [S0 * (u**j) * (d**(N - j)) for j in range(N + 1)]
    # terminal payoffs
    if kind == "call":
        V = [max(0.0, s - K) for s in S]
    else:
        V = [max(0.0, K - s) for s in S]
    # backward induction
    for i in range(N - 1, -1, -1):
        V = [disc * (p * V[j+1] + (1 - p) * V[j]) for j in range(i + 1)]
    return V[0]

def price_american_binomial(S0, K, r, q, sigma, T, N, kind="put", cash_divs=None):
    """American option via CRR binomial with discrete cash dividends.
    cash_divs: list of (t_frac, amount) with t_frac in [0,1], relative to T.
    If you only need European pricing, use price_european_binomial.
    """
    if N <= 0:
        raise ValueError("N must be positive")
    dt = T / N
    u, d = _crr_params(sigma, dt)
    disc = exp(-r * dt)
    # Use q as continuous dividend yield for risk-neutral p, but discrete cash_divs are applied to S at specific steps.
    p = (exp((r - q) * dt) - d) / (u - d)

    # prepare dividend schedule per step (backward indexing convenience)
    divs_by_step = [0.0] * (N + 1)
    if cash_divs:
        for t_frac, amt in cash_divs:
            if not (0.0 <= t_frac <= 1.0):
                raise ValueError("t_frac must be in [0,1]")
            step = round(t_frac * N)
            if step < 0: step = 0
            if step > N: step = N
            divs_by_step[step] += float(amt)

    # terminal node spot prices
    S = [S0 * (u**j) * (d**(N - j)) for j in range(N + 1)]

    def intrinsic(s):
        return max(0.0, (s - K) if kind == "call" else (K - s))

    V = [intrinsic(s) for s in S]

    # backward induction
    for i in range(N - 1, -1, -1):
        # continuation values
        V = [disc * (p * V[j+1] + (1 - p) * V[j]) for j in range(i + 1)]
        # roll back spot prices by one up-step
        S = [s / u for s in S[:i + 1]]
        # apply any cash dividend at this step (reduce spot by dividend amount; floor at 0)
        if divs_by_step[i] != 0.0:
            dv = divs_by_step[i]
            S = [max(0.0, s - dv) for s in S]
        # early exercise check
        V = [max(V[j], intrinsic(S[j])) for j in range(i + 1)]
    return V[0]
