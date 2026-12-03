import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


class AgronomicFeatureEngineer(BaseEstimator, TransformerMixin):
    """
    Leak-free domain feature transformer for soil NPK and environmental parameters.
    Fits statelessly on row-level inputs so train/val/test and FastAPI inference
    apply identical transformations inside model_pipeline.joblib.
    """

    def __init__(self, add_ratios: bool = True):
        self.add_ratios = add_ratios
        self.base_cols_ = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

    def fit(self, X, y=None):
        X_df = self._to_dataframe(X)
        self.feature_names_in_ = np.asarray(list(X_df.columns), dtype=object)
        return self

    def transform(self, X):
        df = self._to_dataframe(X).copy()
        if self.add_ratios:
            eps = 1e-5
            df["NPK_total"] = df["N"] + df["P"] + df["K"]
            df["N_to_P_ratio"] = df["N"] / (df["P"] + eps)
            df["N_to_K_ratio"] = df["N"] / (df["K"] + eps)
            df["P_to_K_ratio"] = df["P"] / (df["K"] + eps)
            df["temp_humidity_index"] = (df["temperature"] * df["humidity"]) / 100.0
            df["moisture_supply_index"] = df["rainfall"] * (df["humidity"] / 100.0)
            df["ph_deviation_neutral"] = np.abs(df["ph"] - 7.0)
        return df

    def get_feature_names_out(self, input_features=None):
        cols = list(self.base_cols_)
        if self.add_ratios:
            cols.extend([
                "NPK_total",
                "N_to_P_ratio",
                "N_to_K_ratio",
                "P_to_K_ratio",
                "temp_humidity_index",
                "moisture_supply_index",
                "ph_deviation_neutral",
            ])
        return np.asarray(cols, dtype=object)

    def _to_dataframe(self, X):
        if isinstance(X, pd.DataFrame):
            return X[self.base_cols_]
        return pd.DataFrame(X, columns=self.base_cols_)