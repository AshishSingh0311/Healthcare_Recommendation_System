from collections import defaultdict

from database import get_patient, load_medicines
from disease_prediction import predict_disease, model_accuracy
from medicine_recommendation import recommend_medicines

DIET_PLANS = {
    'Flu': ['Hydrating soups', 'Warm liquids', 'Balanced protein intake'],
    'Migraine': ['Magnesium-rich foods', 'Avoid caffeine spikes', 'Regular small meals'],
    'Diabetes': ['Low glycemic index meals', 'High fiber vegetables', 'Lean protein'],
    'Heart Disease': ['Low-sodium diet', 'Healthy fats', 'Whole grains'],
    'General Checkup': ['Balanced diet', 'Colorful vegetables', 'Hydration']
}

EXERCISE_PLANS = {
    'Flu': ['Light stretching', 'Walking after rest', 'Breathing exercises'],
    'Migraine': ['Gentle yoga', 'Neck mobility drills', 'Walking in fresh air'],
    'Diabetes': ['Brisk walking', 'Resistance training', 'Cycling'],
    'Heart Disease': ['Low-impact cardio', 'Walking', 'Stationary cycling'],
    'General Checkup': ['Daily walk', 'Bodyweight exercises', 'Stretch breaks']
}

HEALTH_ARTICLES = {
    'Flu': ['Understanding flu symptoms', 'When to rest vs see a doctor'],
    'Migraine': ['Migraine triggers and prevention', 'Dealing with light sensitivity'],
    'Diabetes': ['Managing blood sugar', 'Healthy meal planning for diabetes'],
    'Heart Disease': ['Heart-healthy habits', 'Recognizing early warning signs'],
    'General Checkup': ['Building a sustainable wellness routine', 'How to read basic health metrics']
}

HEALTH_TIPS = {
    'Flu': ['Stay hydrated', 'Sleep at least 8 hours', 'Use warm compresses'],
    'Migraine': ['Dim bright lights', 'Maintain sleep schedule', 'Stay calm and breathe'],
    'Diabetes': ['Monitor glucose regularly', 'Keep a food diary', 'Stay active daily'],
    'Heart Disease': ['Limit salt intake', 'Manage stress', 'Avoid smoking'],
    'General Checkup': ['Drink water regularly', 'Keep mobile', 'Track your mood']
}

SIMILARITY_HISTORY = [
    {'conditions': ['diabetes'], 'recommendations': ['Low glycemic diet', 'Daily walk', 'Blood sugar tracking']},
    {'conditions': ['heart disease'], 'recommendations': ['Low sodium diet', 'Regular cardio', 'Stress reduction']},
    {'conditions': ['hypertension'], 'recommendations': ['Limit salt', 'Relaxation breathing', 'Monitor BP daily']},
    {'conditions': ['none'], 'recommendations': ['Balanced plate', 'Stay active', 'Annual health check']}
]


def _build_collaborative_recommendations(patient_conditions, disease):
    results = defaultdict(int)
    conditions = {str(cond).strip().lower() for cond in patient_conditions.split(',') if cond}
    for history in SIMILARITY_HISTORY:
        similarity = len(conditions & set(history['conditions']))
        if similarity > 0:
            for rec in history['recommendations']:
                results[rec] += similarity

    if not results:
        return ['Follow general health guidelines and consult your doctor']

    sorted_recs = sorted(results.items(), key=lambda item: item[1], reverse=True)
    return [item[0] for item in sorted_recs][:5]


def generate_recommendation(patient_id, age, bp, glucose, heart_rate, symptoms):
    patient = get_patient(patient_id)
    if patient is None:
        return {
            'error': 'Patient not found',
            'patient_id': patient_id
        }

    disease = predict_disease(age, bp, glucose, heart_rate, symptoms)
    medicines_df = load_medicines()
    medicine_recommendations = recommend_medicines(disease, medicines_df)
    dietary_recommendations = DIET_PLANS.get(disease, DIET_PLANS['General Checkup'])
    exercise_recommendations = EXERCISE_PLANS.get(disease, EXERCISE_PLANS['General Checkup'])
    article_recommendations = HEALTH_ARTICLES.get(disease, HEALTH_ARTICLES['General Checkup'])
    tip_recommendations = HEALTH_TIPS.get(disease, HEALTH_TIPS['General Checkup'])
    collaborative_recs = _build_collaborative_recommendations(patient.get('conditions', ''), disease)
    accuracy = model_accuracy()

    return {
        'patient_id': patient_id,
        'patient_name': patient.get('name'),
        'age': int(patient.get('age', 0)) if str(patient.get('age')).isdigit() else None,
        'predicted_disease': disease,
        'recommended_medicines': medicine_recommendations,
        'diet_plans': dietary_recommendations,
        'exercise_plans': exercise_recommendations,
        'health_articles': article_recommendations,
        'health_tips': tip_recommendations,
        'collaborative_recommendations': collaborative_recs,
        'symptoms': symptoms,
        'prediction_accuracy': f'{accuracy}%'
    }
