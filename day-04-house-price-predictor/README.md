# Day 04: House Price Predictor 🏠

**Theme:** ML Regression · **Stack:** Python (standard library only)

Predicts house price in lakh ₹ from sqft, bedrooms, bathrooms, age and
distance to city centre — using multiple linear regression trained with
gradient descent, written from scratch (no sklearn).

## How it works
1. Generates 240 synthetic houses in code (fixed seed, no downloads).
2. Standardizes features (z-score) so gradient descent converges fast.
3. Trains on 192 houses, tests on 48 unseen houses.
4. Reports MAE, RMSE and R², plus which features move price most.

## Run it
```bash
python3 main.py          # train + sample predictions
python3 chart.py         # writes price_chart.svg (actual vs predicted)
python3 -m unittest test_house_price_predictor -v
```

## Sample output
```
Test metrics: {'MAE_lakh': 2.16, 'RMSE_lakh': 2.77, 'R2': 0.992}
  sqft         +23.29
  distance_km  -6.45
  bedrooms     +6.36
  1200 sqft, 3 bed, 2 bath, 5 yrs, 6 km -> Rs 55.58 lakh
```
Full output: [sample_output.txt](sample_output.txt)

## What I learned
- Feature scaling matters: without it, sqft (thousands) drowns out
  bedrooms (single digits) and gradient descent crawls.
- Standardized weights double as feature importance — size dominates,
  distance from city centre is the biggest negative factor.
