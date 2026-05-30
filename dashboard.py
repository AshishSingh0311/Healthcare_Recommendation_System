import pandas as pd

from database import load_medicines, load_patients, load_users
from disease_prediction import model_accuracy


def get_dashboard_metrics():
    users = load_users()
    patients = load_patients()
    medicines = load_medicines()

    disease_counts = patients['conditions'].str.lower().value_counts().to_dict() if not patients.empty else {}
    medicine_counts = len(medicines)
    total_users = len(users)
    total_patients = len(patients)
    accuracy = model_accuracy()

    return {
        'total_users': total_users,
        'total_patients': total_patients,
        'total_medicines': medicine_counts,
        'disease_distribution': disease_counts,
        'prediction_accuracy': f'{accuracy}%',
        'recent_patients': patients.head(5).to_dict(orient='records'),
        'recent_medicines': medicines.head(5).to_dict(orient='records')
    }


def show_dashboard():
    metrics = get_dashboard_metrics()
    print('=== Healthcare Dashboard ===')
    print(f"Total users: {metrics['total_users']}")
    print(f"Total patients: {metrics['total_patients']}")
    print(f"Total medicines: {metrics['total_medicines']}")
    print(f"Model prediction accuracy: {metrics['prediction_accuracy']}")
    print('\nDisease distribution:')
    for disease, count in metrics['disease_distribution'].items():
        print(f' - {disease}: {count}')


if __name__ == '__main__':
    show_dashboard()
