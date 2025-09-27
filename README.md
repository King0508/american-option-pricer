# American Option Lattice (with Discrete Dividends)

A minimal, production-style implementation of **American option pricing** via a **binomial lattice (CRR)** with:
- Early exercise (American) and European pricing
- **Discrete cash dividends**
- Finite-difference **Greeks** (Δ, Γ, Θ, Vega)
- Unit tests (pytest) and a reproducible notebook
- CI via GitHub Actions (Python)

This project is intentionally compact but demonstrates valuation modeling, testing, and repo hygiene. It’s a great fit for **Portfolio Valuation & Complex Securities** roles.

## Quick start

```bash
# Create and activate a venv (Mac/Linux)
python -m venv .venv
source .venv/bin/activate

# Windows PowerShell
# python -m venv .venv
# .venv\Scripts\Activate.ps1

pip install -U pip
pip install -r requirements.txt

pytest -q
jupyter notebook notebooks/demo.ipynb
```

## Project layout

```
.
├── lattice_option
│   ├── __init__.py
│   ├── lattice.py
│   └── greeks.py
├── tests
│   └── test_lattice.py
├── notebooks
│   └── demo.ipynb
├── cpp
│   ├── lattice.hpp
│   ├── lattice.cpp
│   └── CMakeLists.txt
├── r
│   ├── lattice.R
│   └── tests/testthat/test_lattice.R
├── .github/workflows/python-tests.yml
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## Notes

- **Dividends**: modeled as cash amounts applied at specific lattice steps on backward induction (simple, effective).
- **Validation**: Convergence of European price to Black–Scholes as steps → large; American put ≥ European put.
- **Extensions**: Add trinomial, discrete **proportional** dividends (q), early-exercise boundary plots, C++ speed-up via pybind11, or R visualization.

## License
MIT
