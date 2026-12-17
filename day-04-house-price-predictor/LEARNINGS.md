# Day 04 Learnings — House Price Predictor

- **Regression vs classification:** Day 02 predicted a yes/no (churn);
  today predicts a number (price). Same gradient-descent idea, different
  loss (MSE) and metrics (MAE / RMSE / R² instead of accuracy).
- **Standardization is not optional** when features live on different
  scales (sqft in thousands vs bedrooms in single digits).
- **Standardized weights = feature importance.** sqft dominates
  (+23.3 lakh per std-dev); distance to city centre hurts most (-6.5).
- **R² 0.992 on unseen houses** — synthetic data is clean; real housing
  data would need location, furnishing, floor, etc. and would score lower.
- Next step idea: compare this from-scratch model with sklearn's
  LinearRegression / RandomForest on the same split.
