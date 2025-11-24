# predictor/views.py (Updated to Match Notebook Logic)
import pandas as pd
import numpy as np
from django.shortcuts import render
from django.http import JsonResponse
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
import os
import traceback

# Global variables
model = None
scaler = None
label_encoders = {}
drug_names = []
program_names = []

def load_model():
    global model, scaler, label_encoders, drug_names, program_names
    try:
        csv_path = os.path.join(os.path.dirname(__file__), "drug_recovery_dataset .csv")
        print(f"Attempting to load CSV from: {csv_path}")
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"CSV file not found at {csv_path}")
        
        df = pd.read_csv(csv_path)
        print(f"CSV loaded successfully. Shape: {df.shape}")

        # Encoding (exact as notebook)
        label_encoders = {}
        for col in df.columns:
            if df[col].dtype == "object":
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col])
                label_encoders[col] = le
                if col == "Drug_Type":
                    drug_names = list(le.classes_)
                if col == "Recovery_Program":
                    program_names = list(le.classes_)
        print(f"Encoded columns. Drug names: {drug_names}")
        print(f"Program names: {program_names}")

        # Convert to class (exact as notebook)
        def convert_to_class(x):
            if x <= 6:
                return 0  # Short
            elif x <= 12:
                return 1  # Medium
            else:
                return 2  # Long

        df["Recovery_Class"] = df["Recovery_Time_Months"].apply(convert_to_class)

        X = df.drop(["Recovery_Time_Months", "Recovery_Class"], axis=1)
        y = df["Recovery_Class"]

        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        print("Scaler fitted.")

        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42
        )

        model = RandomForestClassifier(n_estimators=200, random_state=42)
        model.fit(X_train, y_train)
        print("Model trained successfully.")
    except Exception as e:
        print(f"CSV/Model load failed: {e}")
        print(traceback.format_exc())
        # Fallback with full notebook classes
        fallback_data = {
            "Age": [25, 35, 45, 30, 40],
            "Gender": ["Male", "Female", "Male", "Female", "Male"],
            "Drug_Type": ["Alcohol", "Cannabis", "Cocaine", "Heroin", "Meth"],
            "Addiction_Severity": [5, 7, 3, 8, 6],
            "Daily_Usage": [5.0, 7.5, 4.0, 6.5, 5.5],
            "Years_Using": [2, 5, 10, 3, 7],
            "Mental_Health_Score": [6.0, 4.5, 7.5, 5.0, 6.5],
            "Recovery_Program": ["Counseling", "Medication", "Rehab", "Rehab + Therapy", "Counseling"],
            "Recovery_Time_Months": [8, 15, 5, 20, 12]
        }
        df = pd.DataFrame(fallback_data)
        
        # Encode categoricals (exact classes as notebook)
        label_encoders = {}
        # Gender: Female=0, Male=1
        le_gender = LabelEncoder()
        df["Gender"] = le_gender.fit_transform(df["Gender"])
        label_encoders["Gender"] = le_gender
        
        # Drug_Type: Alcohol=0, Cannabis=1, Cocaine=2, Heroin=3, Meth=4
        le_drug = LabelEncoder()
        df["Drug_Type"] = le_drug.fit_transform(df["Drug_Type"])
        label_encoders["Drug_Type"] = le_drug
        drug_names = ["Alcohol", "Cannabis", "Cocaine", "Heroin", "Meth"]
        
        # Recovery_Program: Counseling=0, Medication=1, Rehab=2, Rehab + Therapy=3
        le_program = LabelEncoder()
        df["Recovery_Program"] = le_program.fit_transform(df["Recovery_Program"])
        label_encoders["Recovery_Program"] = le_program
        program_names = ["Counseling", "Medication", "Rehab", "Rehab + Therapy"]
        
        # Classes
        def convert_to_class(x):
            if x <= 6: return 0
            elif x <= 12: return 1
            else: return 2
        df["Recovery_Class"] = df["Recovery_Time_Months"].apply(convert_to_class)

        X = df.drop(["Recovery_Time_Months", "Recovery_Class"], axis=1)
        y = df["Recovery_Class"]

        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        print("Fallback model trained with dummy data. Predictions will be approximate.")

class_labels = {0: "Short (0–6 months)", 1: "Medium (6–12 months)", 2: "Long (12+ months)"}

# Load on import
load_model()

def predict_view(request):
    if request.method == "POST":
        try:
            # Get form data with defaults
            age = float(request.POST.get("age", 25))
            gender_str = request.POST.get("gender", "Male")
            # Exact encoding: Female=0, Male=1
            gender = label_encoders["Gender"].transform([gender_str])[0] if gender_str in label_encoders["Gender"].classes_ else 1
            drug_name = request.POST.get("drug_name", drug_names[0])
            addiction_severity = float(request.POST.get("addiction_severity", 5))
            daily_usage = float(request.POST.get("daily_usage", 5.0))
            years_using = float(request.POST.get("years_using", 2))
            mental_health_score = float(request.POST.get("mental_health_score", 6))
            recovery_program_str = request.POST.get("recovery_program", "Counseling")
            # Exact encoding for program
            recovery_program = label_encoders["Recovery_Program"].transform([recovery_program_str])[0] if recovery_program_str in label_encoders["Recovery_Program"].classes_ else 0

            # Encode drug (exact)
            drug_encoded = label_encoders["Drug_Type"].transform([drug_name])[0] if drug_name in label_encoders["Drug_Type"].classes_ else 0

            # Prepare input (columns exact as notebook)
            input_df = pd.DataFrame({
                "Age": [age],
                "Gender": [gender],
                "Drug_Type": [drug_encoded],
                "Addiction_Severity": [addiction_severity],
                "Daily_Usage": [daily_usage],
                "Years_Using": [years_using],
                "Mental_Health_Score": [mental_health_score],
                "Recovery_Program": [recovery_program]
            })

            scaled_data = scaler.transform(input_df)
            pred_class = model.predict(scaled_data)[0]
            pred_prob = model.predict_proba(scaled_data)[0]

            result = {
                "predicted_class": class_labels[pred_class],
                "prob_short": float(pred_prob[0]),
                "prob_medium": float(pred_prob[1]),
                "prob_long": float(pred_prob[2]),
            }
            return JsonResponse(result)
        except Exception as e:
            print(f"Prediction error: {e}")
            print(traceback.format_exc())
            return JsonResponse({"error": f"Prediction failed: {str(e)}"}, status=400)

    # GET: Render template with full lists
    context = {
        "drug_names": drug_names,
        "program_names": program_names,
    }
    return render(request, "predictor/index.html", context)