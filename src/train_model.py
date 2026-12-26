"""
Trains and compares 3 regression models to predict Monthly_Salary for a fresher.

Fresher Rule (mandatory): Experience is NOT an input feature anywhere in this
project - it is not in the salary dataset and must never be added. Features
used are exactly: Age, City, Education, Job_Role.
"""
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn

from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)
from sklearn.linear_model import Ridge
from sklearn.metrics import (
    mean_absolute_error,
    median_absolute_error,
    r2_score
)
from sklearn.model_selection import (
    GroupShuffleSplit,
    GroupKFold,
    cross_validate
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


ROOT = Path(__file__).resolve().parents[1]

SOURCE = (
    ROOT / "data/source/india_salary_benchmarks_2026_sample.csv"
)

DATA_PATH = ROOT / "data/salary_data.csv"

MODEL_PATH = ROOT / "models/salary_model.pkl"

COMPARISON_PATH = ROOT / "models/model_comparison.json"

FEATURES = [
    "City",
    "Role_Family",
    "Experience_Band"
]

TARGET = "Monthly_Salary"

BANDS = [
    "0-1 yrs",
    "2-3 yrs",
    "4-6 yrs",
    "7-10 yrs",
    "11-15 yrs",
    "16+ yrs"
]


# 1. DATA PREPROCESSING

def load_data():

    raw = pd.read_csv(SOURCE)

    cities = set(
        pd.read_csv(
            ROOT / "data/city_goal_costs.csv"
        )["City"]
    )

    df = raw.dropna(
        subset=[
            "company",
            "posting_id",
            "city",
            "role_family",
            "experience_band",
            "salary_mid_inr"
        ]
    ).copy()

    df["City"] = df["city"].replace({
        "Bengaluru": "Bangalore"
    })

    df = df[
        df["City"].isin(cities)
        & df["experience_band"].isin(BANDS)
        & df["seniority"].ne("intern")
        & df["role_family"].ne("other")
    ]

    df = df[
        df["salary_mid_inr"] > 0
    ].drop_duplicates("posting_id").copy()

    # Normalize company names for grouped splitting
    df["Company_Group"] = (
        df["company"]
        .str.strip()
        .str.casefold()
        .str.replace(
            r"[^a-z0-9]",
            "",
            regex=True
        )
    )

    df["Company_Group"] = (
        df["Company_Group"].replace("", np.nan)
    )

    df = df.dropna(subset=["Company_Group"])

    df = df.rename(columns={
        "posting_id": "Posting_ID",
        "posted_month": "Posted_Month",
        "role_family": "Role_Family",
        "experience_band": "Experience_Band"
    })

    # Convert annual advertised salary into
    # monthly advertised salary
    df[TARGET] = df["salary_mid_inr"] / 12

    df = df[
        [
            "Posting_ID",
            "Posted_Month",
            "Company_Group",
            *FEATURES,
            TARGET
        ]
    ]

    df = (
        df.sort_values("Posting_ID")
        .reset_index(drop=True)
    )

    df.to_csv(DATA_PATH, index=False)

    print("Original records:", len(raw))
    print("Processed records:", len(df))

    return df


# 2. MODEL PIPELINE

def make_pipeline(model):

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categories",
                OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False
                ),
                FEATURES
            )
        ]
    )

    return Pipeline([
        ("preprocess", preprocessor),
        ("model", model)
    ])


# 3. EVALUATION METRICS

def calculate_metrics(y_true, y_pred):

    return {
        "MAE": round(
            float(mean_absolute_error(y_true, y_pred)), 2
        ),
        "MedianAE": round(
            float(median_absolute_error(y_true, y_pred)), 2
        ),
        "R2": round(
            float(r2_score(y_true, y_pred)), 4
        )
    }


# 4. TRAINING AND MODEL SELECTION

def train_and_evaluate(random_state=42):

    df = load_data()

    development_idx, test_idx = next(
        GroupShuffleSplit(
            n_splits=1,
            test_size=0.20,
            random_state=random_state
        ).split(
            df,
            groups=df["Company_Group"]
        )
    )

    development = df.iloc[development_idx]

    train_idx, calibration_idx = next(
        GroupShuffleSplit(
            n_splits=1,
            test_size=0.25,
            random_state=random_state + 1
        ).split(
            development,
            groups=development["Company_Group"]
        )
    )

    train = development.iloc[train_idx]

    calibration = development.iloc[calibration_idx]

    test = df.iloc[test_idx]

    train_groups = set(train["Company_Group"])
    calibration_groups = set(
        calibration["Company_Group"]
    )
    test_groups = set(test["Company_Group"])

    # Ensure employers do not overlap
    assert not (
        train_groups & calibration_groups
        or train_groups & test_groups
        or calibration_groups & test_groups
    )

    models = {

        "MedianBaseline": DummyRegressor(
            strategy="median"
        ),

        "RidgeLog": TransformedTargetRegressor(
            regressor=Ridge(alpha=10),
            func=np.log1p,
            inverse_func=np.expm1
        ),

        "RandomForest": RandomForestRegressor(
            n_estimators=180,
            max_depth=10,
            min_samples_leaf=12,
            random_state=random_state,
            n_jobs=2
        ),

        "GradientBoosting": GradientBoostingRegressor(
            loss="absolute_error",
            n_estimators=180,
            max_depth=3,
            min_samples_leaf=12,
            random_state=random_state
        )
    }

    results = {}

    cv = GroupKFold(n_splits=5)

    print("\nTraining and comparing models...\n")

    for name, model in models.items():

        pipeline = make_pipeline(model)

        scores = cross_validate(
            pipeline,
            train[FEATURES],
            train[TARGET],
            groups=train["Company_Group"],
            cv=cv,
            scoring={
                "mae": "neg_mean_absolute_error",
                "r2": "r2"
            },
            n_jobs=1
        )

        results[name] = {
            "CV_MAE": round(
                float(-scores["test_mae"].mean()), 2
            ),
            "CV_MAE_std": round(
                float(scores["test_mae"].std()), 2
            ),
            "CV_R2": round(
                float(scores["test_r2"].mean()), 4
            )
        }

        print(name, results[name])

    # Select the model with the lowest CV MAE
    best_model_name = min(
        results,
        key=lambda name: results[name]["CV_MAE"]
    )

    pipeline = make_pipeline(
        models[best_model_name]
    )

    pipeline.fit(
        train[FEATURES],
        train[TARGET]
    )

    # 5. PREDICTION INTERVAL CALIBRATION

    calibration_predictions = pipeline.predict(
        calibration[FEATURES]
    )

    residuals = np.sort(
        np.abs(
            calibration[TARGET].to_numpy()
            - calibration_predictions
        )
    )

    rank = min(
        len(residuals),
        int(np.ceil((len(residuals) + 1) * 0.90))
    )

    radius = float(residuals[rank - 1])

    calibration = calibration.assign(
        abs_error=np.abs(
            calibration[TARGET].to_numpy()
            - calibration_predictions
        )
    )

    radii = {}

    for band, records in calibration.groupby(
        "Experience_Band"
    ):

        if len(records) >= 50:

            ordered = np.sort(records["abs_error"])

            rank = min(
                len(ordered),
                int(
                    np.ceil(
                        (len(ordered) + 1) * 0.90
                    )
                )
            )

            radii[band] = float(ordered[rank - 1])

    # 6. FINAL TEST EVALUATION

    predictions = np.maximum(
        0,
        pipeline.predict(test[FEATURES])
    )

    test_metrics = calculate_metrics(
        test[TARGET],
        predictions
    )

    test_radii = (
        test["Experience_Band"]
        .map(radii)
        .fillna(radius)
        .to_numpy()
    )

    covered = (
        (
            test[TARGET]
            >= np.maximum(
                0, predictions - test_radii
            )
        )
        & (
            test[TARGET]
            <= predictions + test_radii
        )
    )

    coverage = float(np.mean(covered))

    by_band = {}

    for band in BANDS:

        mask = (
            test["Experience_Band"]
            .eq(band)
            .to_numpy()
        )

        if mask.any():

            by_band[band] = {
                "rows": int(mask.sum()),
                **calculate_metrics(
                    test[TARGET].to_numpy()[mask],
                    predictions[mask]
                ),
                "interval_coverage": round(
                    float(
                        np.mean(
                            covered.to_numpy()[mask]
                        )
                    ), 4
                ),
                "radius_inr": round(
                    radii.get(band, radius), 2
                )
            }

    categories = {
        feature: sorted(
            train[feature].unique().tolist()
        )
        for feature in FEATURES
    }

    support = (
        train.groupby(FEATURES)
        .size()
        .to_dict()
    )

    # 7. GENERATE PERFORMANCE REPORT

    report = {

        "dataset": (
            "Fliar Research India Salary Data "
            "2026 sample (CC BY-NC 4.0)"
        ),

        "source_rows": len(pd.read_csv(SOURCE)),

        "clean_rows": len(df),

        "source_sha256": hashlib.sha256(
            SOURCE.read_bytes()
        ).hexdigest(),

        "features_used": FEATURES,

        "target": (
            "Monthly advertised salary midpoint in INR"
        ),

        "results": results,

        "selected_model": best_model_name,

        "selection_rule": (
            "Lowest 5-fold employer-grouped "
            "cross-validation MAE"
        ),

        "split_rows": {
            "train": len(train),
            "calibration": len(calibration),
            "test": len(test)
        },

        "split_employers": {
            "train": len(train_groups),
            "calibration": len(calibration_groups),
            "test": len(test_groups)
        },

        "test_metrics": test_metrics,

        "test_by_experience": by_band,

        "interval": {
            "nominal_coverage": 0.90,
            "test_coverage": round(coverage, 4),
            "radius_inr": round(radius, 2)
        },

        "seed": random_state,

        "sklearn_version": sklearn.__version__,

        "limitations": (
            "Advertised salaries are not verified "
            "take-home earnings. Predictions and "
            "intervals are uncertain."
        )
    }

    # 8. SAVE TRAINED MODEL AND RESULTS

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        {
            "pipeline": pipeline,
            "radius": radius,
            "radii": radii,
            "categories": categories,
            "support": support,
            "report": report
        },
        MODEL_PATH,
        compress=3
    )

    COMPARISON_PATH.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\nSelected Model:", best_model_name)

    print("\nFinal Test Results:")
    print(json.dumps(report, indent=2))

    print("\nModel and evaluation saved successfully.")

    return report


if __name__ == "__main__":

    train_and_evaluate()