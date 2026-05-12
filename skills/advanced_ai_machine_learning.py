import os
import subprocess
import json
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn import metrics
import numpy as np
import pandas as pd

class AdvancedAiMachineLearningSkill:
    def __init__(self, brain_ref=None):
        self.brain = brain_ref

    def execute(self, action_type: str, params: dict) -> dict:
        try:
            if action_type == "train_model":
                # Load data
                data = pd.read_csv(params["data_path"])
                # Split data into features and target
                X = data[params["features"]]
                y = data[params["target"]]
                # Split data into training and testing sets
                X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=params["test_size"], random_state=params["random_state"])
                # Create and train model
                model = LinearRegression()
                model.fit(X_train, y_train)
                # Make predictions
                predictions = model.predict(X_test)
                # Evaluate model
                mae = metrics.mean_absolute_error(y_test, predictions)
                mse = metrics.mean_squared_error(y_test, predictions)
                rmse = np.sqrt(mse)
                return {"success": True, "message": "Model trained successfully", "mae": mae, "mse": mse, "rmse": rmse}
            elif action_type == "make_prediction":
                # Load model using joblib (sklearn doesn't have .load() method)
                import joblib
                model = joblib.load(params["model_path"])
                # Make prediction
                prediction = model.predict(params["input_data"])
                return {"success": True, "message": "Prediction made successfully", "prediction": prediction.tolist() if hasattr(prediction, 'tolist') else prediction}
            else:
                return {"success": False, "error": "Invalid action type"}
        except Exception as e:
            return {"success": False, "error": str(e)}