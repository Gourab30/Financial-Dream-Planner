# DreamLedger salary estimator

The bundled scikit-learn 1.8.0 Gradient Boosting model predicts monthly advertised salary midpoint in INR using city, role family and experience band. Age and education are compatibility fields only. See [dataset attribution and transformations](../data/DATASET_CARD.md).

| Candidate | Employer-grouped CV MAE (INR) | CV R² |
|---|---:|---:|
| Median baseline | 59,110.62 | -0.1316 |
| RidgeLog | 50,291.64 | 0.1511 |
| Random Forest | 55,013.18 | 0.2132 |
| Gradient Boosting | 49,474.52 | 0.1392 |

Lowest mean absolute error determined selection. Train, calibration and test sets contained 3,713, 1,547 and 1,360 rows across 859, 287 and 287 employers respectively. Test MAE was INR 43,408.86, median absolute error INR 17,755.16 and R² 0.1652. Reported overall interval coverage was 90.37%. Band coverage varies significantly, falling to 60% among just 15 test examples with 16+ years. Treat predictions and intervals as uncertain.

[Recorded evaluation](model_comparison.json) is authoritative for V2. metrics.json is historical.
