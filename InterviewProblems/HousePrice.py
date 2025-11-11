import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


class AnalysisDataAndFitLinearRegression:

    def __init__(self):
        self.version = 1  # keep Codility's original version

    def analyse_and_fit_lrm(self, path):
        """
        Returns a dict with:
          {
            "summary_dict": {
               "statistics": [mean, std, median, min, max] for Tax where Bathroom==2 & Bedroom==4,
               "data_frame":  DataFrame of rows with Space > 800 sorted by Price desc,
               "number_of_observations": count of rows with Lot >= 80th percentile
            },
            "regression_dict": {
               "model_parameters": {"Intercept": ..., "Bedroom": ..., ..., "Condition": ...},
               "price_prediction": prediction for [3,1500,8,40,1000,2,1,0]
            }
          }
        """
        # 1) Load data
        data = pd.read_csv(path)

        # -------------------- SUMMARY (on RAW data; do NOT drop rows globally) --------------------
        # a) statistics for Tax where Bathroom==2 and Bedroom==4
        mask = (data["Bathroom"] == 2) & (data["Bedroom"] == 4)
        tax_subset = data.loc[mask, "Tax"].dropna()

        if len(tax_subset) == 0:
            statistics = [float("nan")] * 5
        else:
            statistics = [
                float(tax_subset.mean()),           # mean
                float(tax_subset.std(ddof=1)),      # standard deviation (sample)
                float(tax_subset.median()),         # median
                float(tax_subset.min()),            # minimum
                float(tax_subset.max()),            # maximum
            ]

        # b) data_frame: Space > 800, ordered by decreasing Price
        data_frame = (
            data.loc[data["Space"] > 800]
            .sort_values(by="Price", ascending=False)
            .reset_index(drop=True)
        )

        # c) number_of_observations: Lot >= 80th percentile (4th 5-quantile)
        lot_q80 = data["Lot"].quantile(0.8)
        number_of_observations = int((data["Lot"] >= lot_q80).sum())

        summary_dict = {
            "statistics": statistics,
            "data_frame": data_frame,
            "number_of_observations": number_of_observations,
        }

        # -------------------- REGRESSION (after listwise deletion) --------------------
        clean = self._listwise_deletion(data)

        feature_cols = [
            "Bedroom", "Space", "Room", "Lot",
            "Tax", "Bathroom", "Garage", "Condition",
        ]

        if clean.empty:
            # Edge case guard: if everything got dropped, return NaNs for parameters & prediction
            model_parameters = {"Intercept": float("nan")}
            for col in feature_cols:
                model_parameters[col] = float("nan")
            price_prediction = float("nan")
        else:
            X = clean[feature_cols].astype(float).values
            y = clean["Price"].astype(float).values

            model = LinearRegression()
            model.fit(X, y)

            model_parameters = {"Intercept": float(model.intercept_)}
            for name, coef in zip(feature_cols, model.coef_):
                model_parameters[name] = float(coef)

            # Prediction for the specified profile:
            # Bedroom=3, Space=1500, Room=8, Lot=40, Tax=1000, Bathroom=2, Garage=1, Condition=0
            x_new = np.array([[3, 1500, 8, 40, 1000, 2, 1, 0]], dtype=float)
            price_prediction = float(model.predict(x_new)[0])

        regression_dict = {
            "model_parameters": model_parameters,
            "price_prediction": price_prediction,
        }

        return {
            "summary_dict": summary_dict,
            "regression_dict": regression_dict,
        }

    def _listwise_deletion(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Remove any row that contains at least one missing value (listwise deletion).
        """
        return data.dropna()


# -------------------- Local print/debug runner (keep for PyCharm, remove for Codility) --------------------
if __name__ == "__main__":
    from pprint import pprint
    from pathlib import Path

    # Resolve CSV path relative to this script (expects ./data/realest.csv)
    here = Path(__file__).parent
    csv_path = here / "data" / "realest.csv"

    print(f"Working dir: {Path.cwd()}")
    print(f"CSV path: {csv_path.resolve()}")
    print(f"CSV exists? {csv_path.exists()}")

    solver = AnalysisDataAndFitLinearRegression()

    try:
        result = solver.analyse_and_fit_lrm(str(csv_path))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise

    # --- Helpful prints ---
    print("\n--- SUMMARY ---")
    print("number_of_observations:", result["summary_dict"]["number_of_observations"])
    print("statistics (mean, std, median, min, max):", result["summary_dict"]["statistics"])
    print("rows with Space>800:", len(result["summary_dict"]["data_frame"]))

    # Show first few of the filtered/sorted DataFrame
    print("\nDataFrame preview (Space>800, top 5 by Price):")
    try:
        print(result["summary_dict"]["data_frame"].head(5).to_string(index=False))
    except Exception:
        # In case display fails due to very wide data, fall back to dict preview
        pprint(result["summary_dict"]["data_frame"].head(5).to_dict(orient="records"))

    print("\n--- REGRESSION ---")
    params = result["regression_dict"]["model_parameters"]
    print("Intercept:", params["Intercept"])
    for k in ["Bedroom", "Space", "Room", "Lot", "Tax", "Bathroom", "Garage", "Condition"]:
        print(f"{k}: {params[k]}")
    print("price_prediction:", result["regression_dict"]["price_prediction"])
