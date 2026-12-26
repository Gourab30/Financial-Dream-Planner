from pathlib import Path

import joblib
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = ROOT / "models/salary_model.pkl"


# Supported role families

ROLE_LABELS = {
    "software-eng": "Software Engineering",
    "data": "Data & Analytics",
    "devops-cloud": "DevOps & Cloud",
    "design": "Design & UX",
    "it-support": "IT Support",
    "product": "Product Management",
    "security": "Cybersecurity",
    "finance": "Finance & Accounting",
    "sales": "Sales",
    "marketing": "Marketing",
    "hr": "HR",
    "admin": "Administration",
    "operations": "Operations",
    "customer-service": "Customer Service",
    "manufacturing": "Manufacturing",
    "healthcare": "Healthcare",
    "education": "Education",
    "legal": "Legal",
    "logistics": "Logistics",
    "retail-hospitality": "Retail & Hospitality",
    "construction": "Construction",
    "science-research": "Research"
}


# Map previous project job roles
# to the new dataset role families

LEGACY_ROLES = {
    "software engineer": "software-eng",
    "web developer": "software-eng",
    "qa engineer": "software-eng",
    "data analyst": "data",
    "data scientist": "data",
    "machine learning engineer": "data",
    "business analyst": "data",
    "devops engineer": "devops-cloud",
    "ui ux designer": "design",
    "ux designer": "design",
    "technical support engineer": "it-support",
    "project coordinator": "operations"
}


class SalaryPredictor:

    def __init__(self, model_path=MODEL_PATH):

        if not Path(model_path).exists():
            raise FileNotFoundError(
                "Trained model missing. "
                "Run python -m src.train_model first."
            )

        self.artifact = joblib.load(model_path)

        self.pipeline = self.artifact["pipeline"]


    # 1. Normalize job roles

    def role_family(self, role):

        role = str(role).strip().casefold()

        canonical = LEGACY_ROLES.get(role, role)

        for key, value in ROLE_LABELS.items():

            if value.casefold() == role:
                canonical = key

        supported_roles = self.artifact[
            "categories"
        ]["Role_Family"]

        if canonical not in supported_roles:

            raise ValueError(
                "Unsupported job role. "
                "Choose an available role family."
            )

        return canonical


    # 2. Return available model inputs

    def options(self):

        categories = self.artifact["categories"]

        experience_bands = [
            "0-1 yrs",
            "2-3 yrs",
            "4-6 yrs",
            "7-10 yrs",
            "11-15 yrs",
            "16+ yrs"
        ]

        return {
            "cities": categories["City"],

            "roles": [
                {
                    "value": role,
                    "label": ROLE_LABELS.get(role, role)
                }
                for role in categories["Role_Family"]
            ],

            "experience_bands": [
                band
                for band in experience_bands
                if band in categories["Experience_Band"]
            ]
        }


    # 3. Predict monthly advertised salary

    def estimate(
        self,
        city,
        job_role,
        experience_band="0-1 yrs"
    ):

        role = self.role_family(job_role)

        city = str(city).strip()

        # Normalize alternative city names
        if city.casefold() == "bengaluru":
            city = "Bangalore"

        supported_cities = {
            city.casefold(): city
            for city in self.artifact[
                "categories"
            ]["City"]
        }

        city = supported_cities.get(
            city.casefold()
        )

        supported_bands = self.artifact[
            "categories"
        ]["Experience_Band"]

        if city is None:

            raise ValueError(
                "Unsupported city."
            )

        if experience_band not in supported_bands:

            raise ValueError(
                "Unsupported experience band."
            )

        input_data = pd.DataFrame([
            {
                "City": city,
                "Role_Family": role,
                "Experience_Band": experience_band
            }
        ])

        prediction = self.pipeline.predict(
            input_data
        )[0]

        salary = round(
            max(0, float(prediction)),
            2
        )


        # 4. Calculate prediction interval

        radius = self.artifact.get(
            "radii", {}
        ).get(
            experience_band,
            self.artifact["radius"]
        )

        lower = round(
            max(0, salary - radius),
            2
        )

        upper = round(
            salary + radius,
            2
        )


        # 5. Check matching training examples

        matching_records = int(
            self.artifact["support"].get(
                (
                    city,
                    role,
                    experience_band
                ),
                0
            )
        )

        if matching_records < 10:

            warning = (
                "Limited matching training examples. "
                "The salary estimate is highly uncertain."
            )

        else:

            warning = (
                "Advertised salary estimate. "
                "Actual salary may vary."
            )


        # 6. Get observed interval coverage

        band_metrics = self.artifact[
            "report"
        ].get(
            "test_by_experience", {}
        ).get(
            experience_band, {}
        )

        coverage = band_metrics.get(
            "interval_coverage", 0
        )


        return {

            "monthly_salary": salary,

            "lower": lower,

            "upper": upper,

            "role_family": role,

            "experience_band": experience_band,

            "matching_training_rows": matching_records,

            "warning": warning,

            "interval_note": (
                "Nominal 90% prediction interval. "
                f"Observed test coverage for this "
                f"experience band was {coverage:.1%}. "
                "Individual results are uncertain."
            )

        }


    # 7. Backward compatibility with existing project

    def predict_monthly_salary(
        self,
        age,
        city,
        education,
        job_role,
        experience_band="0-1 yrs"
    ):

        result = self.estimate(
            city,
            job_role,
            experience_band
        )

        return result["monthly_salary"]