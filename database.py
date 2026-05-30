import hashlib
import os
import pandas as pd

USERS_CSV = 'users.csv'
PATIENTS_CSV = 'patients.csv'
MEDICINES_CSV = 'medicines.csv'


def load_users():
    if not os.path.exists(USERS_CSV):
        users = pd.DataFrame(columns=['user_id', 'name', 'email', 'role', 'password_hash'])
        users.to_csv(USERS_CSV, index=False)
        return users
    return pd.read_csv(USERS_CSV, dtype=str)


def save_users(users_df):
    users_df.to_csv(USERS_CSV, index=False)


def load_patients():
    if not os.path.exists(PATIENTS_CSV):
        patients = pd.DataFrame(columns=['patient_id', 'name', 'age', 'gender', 'conditions'])
        patients.to_csv(PATIENTS_CSV, index=False)
        return patients
    return pd.read_csv(PATIENTS_CSV, dtype=str)


def load_medicines():
    if not os.path.exists(MEDICINES_CSV):
        medicines = pd.DataFrame(columns=['medicine_id', 'name', 'indications', 'dosage', 'precautions', 'side_effects'])
        medicines.to_csv(MEDICINES_CSV, index=False)
        return medicines
    return pd.read_csv(MEDICINES_CSV, dtype=str)


def get_patient(patient_id):
    patients = load_patients()
    patient = patients[patients['patient_id'] == str(patient_id)]
    if patient.empty:
        return None
    return patient.iloc[0].to_dict()


def get_user_by_email(email):
    users = load_users()
    user = users[users['email'].str.lower() == str(email).strip().lower()]
    if user.empty:
        return None
    return user.iloc[0].to_dict()


def hash_password(password):
    return hashlib.sha256(str(password).encode('utf-8')).hexdigest()


def register_user(name, email, password, role='patient'):
    users = load_users()
    if get_user_by_email(email) is not None:
        return None, 'Email already registered'

    next_id = 1
    if not users.empty:
        next_id = int(users['user_id'].max()) + 1

    new_user = {
        'user_id': str(next_id),
        'name': str(name).strip(),
        'email': str(email).strip().lower(),
        'role': str(role).strip(),
        'password_hash': hash_password(password)
    }

    users = pd.concat([users, pd.DataFrame([new_user])], ignore_index=True)
    save_users(users)
    return new_user, None


def authenticate_user(email, password):
    user = get_user_by_email(email)
    if user is None:
        return None

    candidate_hash = hash_password(password)
    if candidate_hash != str(user.get('password_hash', '')).strip():
        return None

    return user
