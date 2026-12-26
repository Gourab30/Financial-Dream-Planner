FROM python:3.14-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DREAM_DB=/state/plans.sqlite3
RUN useradd --create-home planner && mkdir /state && chown planner /state
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py .
COPY src/ src/
COPY frontend/ frontend/
COPY models/salary_model.pkl models/
COPY data/city_goal_costs.csv data/
COPY data/source/LICENSE.txt data/source/
USER planner
EXPOSE 8000
CMD ["sh","-c","exec python -m uvicorn main:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
