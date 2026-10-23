# Model Card: Fresher Salary Predictor

## Model Details
- **Model Name**: AI Financial Dream Planner - Fresher Salary Regressor
- **Model Version**: `1.0.0`
- **Selected Architecture**: `LinearRegression`
- **Framework**: `scikit-learn` Pipeline with `ColumnTransformer` (`OneHotEncoder(handle_unknown='ignore')` + Passthrough)
- **Target Currency**: INR (Indian Rupee, ₹)
- **Date**: 2026-10-23

## Intended Use
- Predicts expected baseline monthly salary for Indian freshers and early-career graduates based on Age, Metropolitan City, Education degree, and Job Role.
- Intended for educational simulations and financial milestone projections (marriage, vehicle, housing).

## Features
| Feature Name | Type | Description |
| :--- | :--- | :--- |
| `Age` | Numeric (Integer) | Candidate age (typically 21-38 in dataset) |
| `City` | Categorical | Target employment city (e.g., Bangalore, Mumbai, Pune, Delhi, Hyderabad, Chennai) |
| `Education` | Categorical | Highest educational degree (e.g., B.Tech, MCA, MBA, B.E., BCA, M.Sc, M.Tech) |
| `Job_Role` | Categorical | Target entry role (e.g., Software Engineer, Data Analyst, Web Developer, QA Engineer) |

### Excluded Features (Fresher Rule)
- `Experience`: **Strictly excluded**. Per project governance and fresher requirements, work experience is never incorporated as an input feature to eliminate bias and data contamination.

## Data Source & Nature
- **Source**: `data/salary_data.csv` (100 sample records).
- **Synthetic vs. Real Analysis**:
  - The dataset represents a curated synthetic distribution calibrated to Indian IT/tech entry-level compensation bands.
  - Salary values align with realistic metropolitan brackets (₹18,000 to ₹123,000 monthly).
  - Clean categorical boundaries and integer values indicate synthetic generation for benchmarking and simulation purposes.

## Data Leakage Audit Findings
- **Fresher Rule Compliance**: `PASSED - Zero experience features`
- **Exact Duplicate Rows**: `0`
- **Duplicate Feature Profiles**: `0`
- **Pipeline Encapsulation**: ColumnTransformer and OneHotEncoder are encapsulated inside sklearn.pipeline.Pipeline, ensuring zero data leakage from validation/test folds into training preprocessor.
- **Overall Leakage Status**: `Clean - No Leakage Detected`

## Measured Performance Benchmarks

### Held-out Test Set (80/20 Split)
| Metric | Value |
| :--- | :--- |
| **R² Score** | `0.8674` |
| **MAE (INR)** | `₹8,597.81` |
| **RMSE (INR)** | `₹9,759.65` |
| **MAPE** | `17.36%` |
| **Predictions within ±10% of Actual** | `25.0%` |

### 5-Fold Cross-Validation (Mean)
| Metric | Value |
| :--- | :--- |
| **Mean R²** | `0.868` |
| **Mean MAE (INR)** | `₹7,497.53` |
| **Mean RMSE (INR)** | `₹9,117.18` |
| **Mean MAPE** | `15.95%` |
| **Predictions within ±10% of Actual** | `39.0%` |

## Model Comparison Summary
| Candidate Model | Test R² | Test MAE (INR) | 5-Fold CV R² | 5-Fold CV MAE (INR) |
| :--- | :--- | :--- | :--- | :--- |
| `LinearRegression` | 0.8674 | ₹8,597.81 | 0.868 | ₹7,497.53 |
| `RandomForestRegressor` | 0.854 | ₹8,084.29 | 0.8605 | ₹7,599.27 |
| `DecisionTreeRegressor` | 0.789 | ₹10,440.55 | 0.766 | ₹9,700.61 |

## Limitations & Ethical Considerations
- **Sample Size**: Trained on 100 benchmark rows; variance may be higher for niche degrees or tier-3 cities.
- **Inflation Drift**: Model predicts nominal salary for the baseline training period; macroeconomic wage shifts require periodic retraining.
- **Educational Simulation**: Not a substitute for formal HR compensation analytics or personal legal advice.
