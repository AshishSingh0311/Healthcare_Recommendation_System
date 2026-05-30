# Healthcare Recommendation System

A complete Python-based healthcare recommendation application built with Streamlit. This project provides user authentication, disease prediction, medicine recommendations, personalized care plans, analytics, and downloadable reports.

## 🚀 Project Overview

This system is designed to help healthcare providers and patients explore smart recommendations based on health inputs and historical data. It includes:

- Login and signup functionality with password hashing
- Predictive disease classification using a machine learning model
- Medicine recommendations with dosage and side effect details
- Personalized lifestyle recommendations (diet, exercise, wellness)
- Analytics dashboards with charts for patients and medicines
- Downloadable data reports and summaries
- Contact form and polished Streamlit UI

## 📁 Files Included

- `app.py` - Main Streamlit application file
- `database.py` - CSV-backed authentication and data-loading utilities
- `disease_prediction.py` - Machine learning model training and disease prediction logic
- `medicine_recommendation.py` - Medicine recommendation lookup utilities
- `recommendation_engine.py` - Personalized recommendation engine
- `dashboard.py` - Dashboard metrics and analytic helpers
- `requirements.txt` - Python dependency list
- `users.csv` - User registry dataset
- `patients.csv` - Patient registry dataset
- `medicines.csv` - Medicine catalog dataset

## ✅ Features

- Secure user registration and login
- Predict disease from symptoms and vitals
- Recommend treatments and supplementary medicines
- Generate personalized diet, exercise, and wellness guidance
- View summary analytics for users, patients, diseases, and medicines
- Export reports as CSV, JSON, and PDF files
- Built with Streamlit for an interactive web interface

## 🛠️ Setup Instructions

1. Open a terminal in the project folder:
   ```powershell
   Set-Location 'c:\Users\ASHIS\Desktop\Healthcare_Recommendation_System'
   ```

2. Create a Python virtual environment (recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

4. Install the PDF dependency if you want PDF exports:
   ```powershell
   pip install reportlab
   ```

5. Run the Streamlit app:
   ```powershell
   streamlit run app.py
   ```

   Or on Windows, use the provided batch file:
   ```powershell
   .\run_app.bat
   ```

6. Open the displayed local URL in a browser (usually `http://localhost:8501`).

## ⚙️ Usage

- Use the login panel to sign in or register a new account.
- Navigate through the sidebar to access:
  - Dashboard
  - Disease Prediction
  - Medicine Recommendation
  - Personalized Recommendation
  - Analytics
  - Contact
  - Reports
- Fill in the disease prediction inputs and generate recommendations.
- Download CSV or Excel reports from the Reports page.

## 📊 Data Files

- `users.csv` contains registered user credentials and profile information.
- `patients.csv` stores example patient records for recommendations and analytics.
- `medicines.csv` contains medicine metadata, indications, dosages, and side effects.

## 📝 Notes

- Passwords are stored using SHA-256 hashing for basic security.
- The disease prediction model is trained on synthetic data and is designed for demonstration purposes.
- Customize `patients.csv` and `medicines.csv` with real data for production use.

## 📞 Contact

Project Owner: **Ashish Vivek Singh**

- Email: `ashishviveksingh@gmail`
- Phone: `8669115801`

---

Enjoy the app and feel free to extend it with additional clinical features, patient monitoring, and interactive reporting capabilities.