#pragma once
#include <vector>
#include <utility>

double priceAmericanBinomial(double S0, double K, double r, double q,
                             double sigma, double T, int N, bool isCall,
                             const std::vector<std::pair<double,double>>& cashDivs);
