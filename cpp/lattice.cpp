#include "lattice.hpp"
#include <cmath>
#include <algorithm>

static inline void crr_params(double sigma, double dt, double& u, double& d) {
    u = std::exp(sigma * std::sqrt(dt));
    d = 1.0 / u;
}

double priceAmericanBinomial(double S0, double K, double r, double q,
                             double sigma, double T, int N, bool isCall,
                             const std::vector<std::pair<double,double>>& cashDivs) {
    if (N <= 0) return NAN;
    double dt = T / N;
    double u, d;
    crr_params(sigma, dt, u, d);
    double disc = std::exp(-r * dt);
    double p = (std::exp((r - q) * dt) - d) / (u - d);

    std::vector<double> divs(N+1, 0.0);
    for (auto &kv : cashDivs) {
        double t_frac = kv.first;
        double amt = kv.second;
        int step = (int)std::llround(t_frac * N);
        if (step < 0) step = 0;
        if (step > N) step = N;
        divs[step] += amt;
    }

    std::vector<double> S(N+1);
    for (int j=0;j<=N;++j) {
        S[j] = S0 * std::pow(u, j) * std::pow(d, N-j);
    }
    auto intrinsic = [&](double s)->double{
        return std::max(0.0, isCall ? (s - K) : (K - s));
    };

    std::vector<double> V(N+1);
    for (int j=0;j<=N;++j) V[j] = intrinsic(S[j]);

    for (int i=N-1;i>=0;--i) {
        for (int j=0;j<=i;++j) {
            V[j] = disc * (p * V[j+1] + (1.0 - p) * V[j]);
        }
        // roll back spots by one up step
        for (int j=0;j<=i;++j) S[j] = S[j] / u;
        // apply cash dividend at step i
        if (divs[i] != 0.0) {
            double dv = divs[i];
            for (int j=0;j<=i;++j) S[j] = std::max(0.0, S[j] - dv);
        }
        for (int j=0;j<=i;++j) {
            V[j] = std::max(V[j], intrinsic(S[j]));
        }
    }
    return V[0];
}
