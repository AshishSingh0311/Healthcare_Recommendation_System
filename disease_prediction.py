import random
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score

SYMPTOM_VOCAB = [
    'fever', 'cough', 'fatigue', 'headache', 'stiff neck', 'sensitivity to light',
    'thirst', 'frequent urination', 'blurred vision', 'shortness of breath',
    'chest pain', 'dizziness', 'nausea', 'joint pain', 'sore throat'
]

DISEASE_PROFILES = {
    'Flu': ['fever', 'cough', 'fatigue', 'sore throat'],
    'Migraine': ['headache', 'stiff neck', 'sensitivity to light', 'nausea'],
    'Diabetes': ['thirst', 'frequent urination', 'blurred vision', 'fatigue'],
    'Heart Disease': ['shortness of breath', 'chest pain', 'dizziness', 'fatigue'],
    'General Checkup': ['fatigue', 'headache', 'nausea']
}

MODEL = None


def _make_features(age, bp, glucose, heart_rate, symptoms):
    symptom_set = {str(item).strip().lower() for item in symptoms if str(item).strip()}
    feature_values = [
        int(age or 0),
        int(bp or 0),
        int(glucose or 0),
        int(heart_rate or 0)
    ]
    for symptom in SYMPTOM_VOCAB:
        feature_values.append(1 if symptom in symptom_set else 0)
    return feature_values


def _build_training_data():
    rows = []
    random.seed(42)
    for disease, required_symptoms in DISEASE_PROFILES.items():
        for _ in range(30):
            age = random.randint(18, 80)
            if disease == 'Diabetes':
                bp = random.randint(120, 160)
                glucose = random.randint(140, 250)
                heart_rate = random.randint(70, 100)
            elif disease == 'Heart Disease':
                bp = random.randint(130, 170)
                glucose = random.randint(90, 150)
                heart_rate = random.randint(80, 110)
            elif disease == 'Flu':
                bp = random.randint(100, 130)
                glucose = random.randint(70, 120)
                heart_rate = random.randint(70, 100)
            elif disease == 'Migraine':
                bp = random.randint(100, 140)
                glucose = random.randint(70, 120)
                heart_rate = random.randint(60, 90)
            else:
                bp = random.randint(100, 140)
                glucose = random.randint(80, 130)
                heart_rate = random.randint(60, 90)

            symptoms = set(required_symptoms)
            extra = random.sample([s for s in SYMPTOM_VOCAB if s not in symptoms], k=2)
            symptoms.update(extra)
            rows.append({
                'age': age,
                'bp': bp,
                'glucose': glucose,
                'heart_rate': heart_rate,
                'symptoms': ';'.join(symptoms),
                'disease': disease
            })

    return pd.DataFrame(rows)


def _build_model():
    global MODEL
    training_df = _build_training_data()
    feature_columns = []
    training_features = []
    training_labels = training_df['disease'].tolist()

    for _, row in training_df.iterrows():
        training_features.append(
            _make_features(row['age'], row['bp'], row['glucose'], row['heart_rate'], row['symptoms'].split(';'))
        )

    MODEL = RandomForestClassifier(n_estimators=120, random_state=42)
    MODEL.fit(training_features, training_labels)
    return MODEL


def predict_disease(age, bp, glucose, heart_rate, symptoms):
    global MODEL
    if MODEL is None:
        _build_model()

    features = _make_features(age, bp, glucose, heart_rate, symptoms)
    prediction = MODEL.predict([features])[0]
    return prediction


def model_accuracy():
    training_df = _build_training_data()
    features = []
    labels = training_df['disease'].tolist()
    for _, row in training_df.iterrows():
        features.append(
            _make_features(row['age'], row['bp'], row['glucose'], row['heart_rate'], row['symptoms'].split(';'))
        )

    model = RandomForestClassifier(n_estimators=120, random_state=42)
    scores = cross_val_score(model, features, labels, cv=5)
    return float(np.round(scores.mean() * 100, 2))
