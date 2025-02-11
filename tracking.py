"""Registra métricas no MLflow quando MLFLOW_TRACKING_URI está definido (pip install mlflow)."""
import os


def log_run(experiment: str, metrics: dict):
    if not os.getenv("MLFLOW_TRACKING_URI"):
        return
    import mlflow

    mlflow.set_experiment(experiment)
    with mlflow.start_run():
        mlflow.log_metrics(metrics)
