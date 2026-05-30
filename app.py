import io
import json

import pandas as pd
import plotly.express as px
import streamlit as st

from database import authenticate_user, load_medicines, load_patients, load_users, register_user
from dashboard import get_dashboard_metrics
from medicine_recommendation import recommend_medicines
from recommendation_engine import generate_recommendation


def apply_custom_style():
    st.markdown(
        """
        <style>
        .stApp {
            background: #ffffff;
            color: #0f172a;
        }
        .block-container {
            padding: 24px 32px 24px 32px;
            max-width: 1200px;
        }
        button,
        .stButton>button,
        [data-testid="stForm"] button {
            background-color: #2563eb !important;
            color: white !important;
            border-radius: 8px !important;
            border: none !important;
            padding: 10px 18px !important;
            min-width: auto !important;
            width: auto !important;
            box-shadow: none !important;
        }
        button:hover,
        .stButton>button:hover,
        [data-testid="stForm"] button:hover {
            background-color: #1d4ed8 !important;
        }
        input[type="text"],
        input[type="password"],
        input[type="number"],
        textarea,
        select,
        .stSelectbox>div>div>div,
        .stMultiSelect>div>div>div {
            border-radius: 8px !important;
            padding: 10px 12px !important;
            border: 1px solid rgba(148, 163, 184, 0.35) !important;
            background: #ffffff !important;
            color: #0f172a !important;
            box-shadow: none !important;
        }
        .stSidebar .sidebar-content,
        .stSidebar .css-1v3fvcr {
            background: #f8fafc !important;
            border-radius: 12px !important;
            padding: 18px 16px 16px 16px !important;
            box-shadow: none !important;
        }
        .card {
            border-radius: 12px;
            padding: 20px;
            background: #ffffff;
            border: 1px solid rgba(226, 232, 240, 0.9);
            margin-bottom: 20px;
        }
        .section-title {
            color: #1f2937;
            font-weight: 700;
        }
        .stMarkdown h2 {
            margin-bottom: 0.4rem;
        }
        .stMarkdown p,
        .stMarkdown li,
        .stMarkdown span {
            color: #475569;
            line-height: 1.6rem;
        }
        .stButton>button {
            min-height: 40px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_list(items):
    if not items:
        st.markdown('No items available.')
        return
    st.markdown('\n'.join(f'- {item}' for item in items))


def login_panel():
    st.sidebar.header('User Access')
    page = st.sidebar.selectbox('Choose action', ['Login', 'Signup'])

    if page == 'Login':
        with st.sidebar.form('login_form'):
            email = st.text_input('Email')
            password = st.text_input('Password', type='password')
            submitted = st.form_submit_button('Login')
            if submitted:
                user = authenticate_user(email, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    st.success(f"Welcome back, {user['name']}!")
                else:
                    st.error('Invalid email or password')
    else:
        with st.sidebar.form('signup_form'):
            name = st.text_input('Full Name')
            email = st.text_input('Email')
            password = st.text_input('Password', type='password')
            role = st.selectbox('Role', ['patient', 'doctor', 'nurse'])
            submitted = st.form_submit_button('Register')
            if submitted:
                user, error = register_user(name, email, password, role)
                if error:
                    st.error(error)
                else:
                    st.success('Account created successfully. Please login.')


def sidebar_navigation():
    return st.sidebar.radio('Navigate', [
        '🏠 Dashboard',
        '🩺 Disease Prediction',
        '💊 Medicine Recommendation',
        '🤖 Personalized Recommendation',
        '📊 Analytics',
        '📩 Contact',
        '📁 Reports'
    ])


def _generate_pdf_report(users, patients, medicines, metrics):
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    except ImportError:
        return None

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph('Healthcare Recommendation System Report', styles['Title']))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f'Report generated on: {pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")}', styles['Normal']))
    elements.append(Spacer(1, 16))

    metrics_data = [
        ['Metric', 'Value'],
        ['Total Users', metrics['total_users']],
        ['Total Patients', metrics['total_patients']],
        ['Total Medicines', metrics['total_medicines']],
        ['Prediction Accuracy', metrics['prediction_accuracy']]
    ]
    metrics_table = Table(metrics_data, colWidths=[200, 250])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -1), 0.25, colors.grey)
    ]))
    elements.append(metrics_table)
    elements.append(Spacer(1, 20))

    def add_summary_table(title, df, columns, max_rows=8):
        elements.append(Paragraph(title, styles['Heading2']))
        elements.append(Spacer(1, 8))
        display_df = df[columns].head(max_rows).astype(str)
        table_data = [display_df.columns.tolist()] + display_df.values.tolist()
        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f3f4f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#111827')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey)
        ]))
        elements.append(table)
        elements.append(Spacer(1, 16))

    add_summary_table('User Registry (sample)', users, ['user_id', 'name', 'email', 'role'])
    add_summary_table('Patient Registry (sample)', patients, ['patient_id', 'name', 'age', 'gender', 'conditions'])
    add_summary_table('Medicine Catalog (sample)', medicines, ['name', 'indications', 'dosage'])

    condition_df = pd.DataFrame.from_dict(metrics['disease_distribution'], orient='index', columns=['patient_count']).reset_index()
    condition_df.columns = ['condition', 'patient_count']
    if not condition_df.empty:
        add_summary_table('Disease Count Summary', condition_df, ['condition', 'patient_count'])

    indication_counts = []
    for _, row in medicines.iterrows():
        for indication in str(row['indications']).split(';'):
            indication_counts.append({'indication': indication.strip(), 'medicine': row['name']})
    indication_summary = pd.DataFrame(indication_counts)
    if not indication_summary.empty:
        top_indications = indication_summary['indication'].value_counts().reset_index(name='count').head(8)
        if top_indications.columns.tolist() == ['index', 'count']:
            top_indications.columns = ['indication', 'count']
        elif top_indications.columns.tolist()[0] != 'indication':
            top_indications.columns = [top_indications.columns.tolist()[0], 'count']
        add_summary_table('Top Medicine Indications', top_indications, ['indication', 'count'])

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()


def _prepare_report_downloads(users, patients, medicines, metrics):
    summary_csv = pd.DataFrame([{
        'total_users': metrics['total_users'],
        'total_patients': metrics['total_patients'],
        'total_medicines': metrics['total_medicines'],
        'prediction_accuracy': metrics['prediction_accuracy']
    }])
    summary_json = json.dumps({
        'metrics': metrics,
        'users': users.to_dict(orient='records'),
        'patients': patients.to_dict(orient='records'),
        'medicines': medicines.to_dict(orient='records')
    }, indent=2)

    col1, col2 = st.columns(2)
    col1.download_button(
        'Download Users CSV',
        users.to_csv(index=False).encode('utf-8'),
        file_name='users_report.csv',
        mime='text/csv'
    )
    col2.download_button(
        'Download Patients CSV',
        patients.to_csv(index=False).encode('utf-8'),
        file_name='patients_report.csv',
        mime='text/csv'
    )
    col1.download_button(
        'Download Medicines CSV',
        medicines.to_csv(index=False).encode('utf-8'),
        file_name='medicines_report.csv',
        mime='text/csv'
    )
    col2.download_button(
        'Download Dashboard Summary CSV',
        summary_csv.to_csv(index=False).encode('utf-8'),
        file_name='dashboard_summary.csv',
        mime='text/csv'
    )
    st.download_button(
        'Download Full JSON Report',
        summary_json.encode('utf-8'),
        file_name='healthcare_report.json',
        mime='application/json'
    )

    pdf_bytes = _generate_pdf_report(users, patients, medicines, metrics)
    if pdf_bytes:
        st.download_button(
            'Download PDF Report',
            pdf_bytes,
            file_name='healthcare_report.pdf',
            mime='application/pdf'
        )
    else:
        st.warning('PDF export requires the reportlab package. Install it using pip install reportlab.')


def dashboard_page():
    metrics = get_dashboard_metrics()
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('## <span class="section-title">Dashboard Overview</span>', unsafe_allow_html=True)
    st.markdown('This page shows core healthcare metrics, charts, and reports in a polished layout.')
    st.markdown('</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric('Total Users', metrics['total_users'])
    col2.metric('Total Patients', metrics['total_patients'])
    col3.metric('Total Medicines', metrics['total_medicines'])
    col4.metric('Prediction Accuracy', metrics['prediction_accuracy'])

    st.markdown('---')
    exp1, exp2 = st.columns(2)
    with exp1:
        st.subheader('Disease Distribution')
        if metrics['disease_distribution']:
            disease_df = pd.DataFrame.from_dict(metrics['disease_distribution'], orient='index', columns=['count']).reset_index()
            disease_df.columns = ['disease', 'count']
            fig = px.bar(disease_df, x='disease', y='count', color='count', title='Disease Count')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info('No disease distribution data available yet.')

    with exp2:
        st.subheader('Patients Overview')
        patients = load_patients()
        if not patients.empty:
            patients['age'] = pd.to_numeric(patients['age'], errors='coerce')
            age_fig = px.histogram(patients, x='age', nbins=8, title='Age Distribution')
            gender_fig = px.pie(patients, names='gender', title='Gender Distribution')
            st.plotly_chart(age_fig, use_container_width=True)
            st.plotly_chart(gender_fig, use_container_width=True)
        else:
            st.info('No patient records available yet.')

    st.markdown('---')
    st.subheader('Recent Records')
    users = load_users()
    patients = load_patients()
    medicines = load_medicines()

    table1, table2, table3 = st.columns(3)
    table1.markdown('**Users**')
    table1.dataframe(users[['user_id', 'name', 'email', 'role']].head(5), use_container_width=True)
    table2.markdown('**Patients**')
    table2.dataframe(patients.head(5), use_container_width=True)
    table3.markdown('**Medicines**')
    table3.dataframe(medicines.head(5), use_container_width=True)

    st.markdown('---')
    st.subheader('Quick Contact')
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('### Ashish Vivek Singh')
        st.write('**Email:** ashishviveksingh@gmail')
        st.write('**Mobile:** 8669115801')
        st.write('Reach out for support, collaboration, and demo requests.')
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('### Need help?')
        st.write('Use the Contact page to send a message directly.')
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('---')
    st.subheader('Download Reports')
    _prepare_report_downloads(users, patients, medicines, metrics)


def disease_prediction_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('## <span class="section-title">Disease Prediction</span>', unsafe_allow_html=True)
    st.markdown('Enter patient vitals and symptoms to get a predicted disease and tailored recommendations.')
    st.markdown('</div>', unsafe_allow_html=True)

    patients = load_patients()
    patient_options = patients['patient_id'].tolist() if not patients.empty else []
    selected_id = st.selectbox('Patient ID', patient_options)

    with st.form('prediction_form'):
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input('Age', min_value=1, max_value=120, value=30)
            bp = st.number_input('Blood Pressure', min_value=60, max_value=200, value=110)
            glucose = st.number_input('Glucose', min_value=50, max_value=300, value=100)
        with col2:
            heart_rate = st.number_input('Heart Rate', min_value=40, max_value=180, value=80)
            symptoms = st.multiselect('Symptoms', [
                'fever', 'cough', 'fatigue', 'headache', 'stiff neck', 'sensitivity to light',
                'thirst', 'frequent urination', 'blurred vision', 'shortness of breath',
                'chest pain', 'dizziness', 'nausea', 'joint pain', 'sore throat'
            ])
        submitted = st.form_submit_button('Predict Disease')

    if submitted:
        if not selected_id or not symptoms:
            st.error('Please select a patient and enter at least one symptom.')
            return

        recommendation = generate_recommendation(selected_id, age, bp, glucose, heart_rate, symptoms)
        st.success('Prediction completed successfully.')
        st.markdown('### Prediction Result')
        st.write('**Predicted disease:**', recommendation['predicted_disease'])
        st.write('**Estimated model accuracy:**', recommendation['prediction_accuracy'])

        st.markdown('### Medicines Suggested')
        st.dataframe(pd.DataFrame(recommendation['recommended_medicines']), use_container_width=True)

        info_col1, info_col2 = st.columns(2)
        with info_col1:
            st.markdown('**Diet Plans**')
            render_list(recommendation['diet_plans'])
            st.markdown('**Health Tips**')
            render_list(recommendation['health_tips'])
        with info_col2:
            st.markdown('**Exercise Plans**')
            render_list(recommendation['exercise_plans'])
            st.markdown('**Collaborative Suggestions**')
            render_list(recommendation['collaborative_recommendations'])


def medicine_recommendation_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('## <span class="section-title">Medicine Recommendation</span>', unsafe_allow_html=True)
    st.markdown('Search medicines by disease and view dosage, precautions, and side effects.')
    st.markdown('</div>', unsafe_allow_html=True)

    disease = st.text_input('Disease name', 'Flu')
    if st.button('Find Medicines'):
        recommendations = recommend_medicines(disease, load_medicines())
        st.dataframe(pd.DataFrame(recommendations), use_container_width=True)


def personalized_recommendation_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('## <span class="section-title">Personalized Recommendation</span>', unsafe_allow_html=True)
    st.markdown('Generate a personalized health plan with diet, exercise, and wellness guidance.')
    st.markdown('</div>', unsafe_allow_html=True)

    patients = load_patients()
    patient_options = patients['patient_id'].tolist() if not patients.empty else []
    selected_id = st.selectbox('Patient ID', patient_options, key='personalized_patient')
    disease_input = st.text_input('Known disease (optional)')
    if st.button('Generate Recommendations'):
        if not selected_id:
            st.error('Please select a patient.')
            return

        patient = patients[patients['patient_id'] == selected_id].iloc[0].to_dict()
        disease = disease_input.strip() or patient.get('conditions', 'General Checkup')
        personalized = generate_recommendation(selected_id, patient.get('age', 30), 110, 100, 80, [disease])

        st.markdown('### Personalized Plan')
        st.write('**Patient name:**', patient.get('name'))
        st.write('**Predicted disease:**', personalized['predicted_disease'])
        st.markdown('**Diet plans**')
        render_list(personalized['diet_plans'])
        st.markdown('**Exercise plans**')
        render_list(personalized['exercise_plans'])
        st.markdown('**Health articles**')
        render_list(personalized['health_articles'])
        st.markdown('**Health tips**')
        render_list(personalized['health_tips'])
        st.markdown('**Collaborative suggestions**')
        render_list(personalized['collaborative_recommendations'])


def analytics_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('## <span class="section-title">Analytics</span>', unsafe_allow_html=True)
    st.markdown('Analyze prediction accuracy, patient distribution, and medicine usage trends.')
    st.markdown('</div>', unsafe_allow_html=True)

    metrics = get_dashboard_metrics()
    patients = load_patients()
    medicines = load_medicines()

    metrics_col1, metrics_col2, metrics_col3, metrics_col4 = st.columns(4)
    metrics_col1.metric('Total Users', metrics['total_users'])
    metrics_col2.metric('Total Patients', metrics['total_patients'])
    metrics_col3.metric('Total Medicines', metrics['total_medicines'])
    metrics_col4.metric('Prediction Accuracy', metrics['prediction_accuracy'])

    if not patients.empty:
        patients['age'] = pd.to_numeric(patients['age'], errors='coerce')
        fig_age = px.histogram(patients, x='age', nbins=8, title='Patient Age Distribution')
        fig_gender = px.pie(patients, names='gender', title='Patient Gender Breakdown')
        st.plotly_chart(fig_age, use_container_width=True)
        st.plotly_chart(fig_gender, use_container_width=True)

    if metrics['disease_distribution']:
        disease_df = pd.DataFrame.from_dict(metrics['disease_distribution'], orient='index', columns=['count']).reset_index()
        disease_df.columns = ['disease', 'count']
        disease_fig = px.bar(disease_df, x='disease', y='count', title='Disease Distribution')
        st.plotly_chart(disease_fig, use_container_width=True)

    if not medicines.empty:
        indications = []
        for _, row in medicines.iterrows():
            for value in str(row['indications']).split(';'):
                indications.append(value.strip())
        indication_summary = pd.DataFrame(indications, columns=['indication'])
        indication_summary = indication_summary['indication'].value_counts().reset_index(name='count')
        indication_summary.columns = ['indication', 'count']
        indication_fig = px.bar(indication_summary, x='indication', y='count', title='Top Medicine Indications')
        st.plotly_chart(indication_fig, use_container_width=True)


def contact_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('## <span class="section-title">Get in Touch</span>', unsafe_allow_html=True)
    st.markdown('Reach out directly to Ashish for project support, collaboration, or feedback.')
    st.markdown('</div>', unsafe_allow_html=True)

    left, right = st.columns([1, 1])
    with left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('### Contact Details')
        st.write('**Name:** Ashish Vivek Singh')
        st.write('**Email:** ashishviveksingh@gmail')
        st.write('**Mobile:** 8669115801')
        st.write('**Role:** Project Owner / Healthcare Specialist')
        st.write('**Message:** Available for demos, support, and consultancy.')
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        with st.form('contact_form'):
            st.markdown('### Send a Message')
            contact_name = st.text_input('Your Name')
            contact_email = st.text_input('Your Email')
            contact_subject = st.text_input('Subject')
            contact_message = st.text_area('Message')
            contact_submit = st.form_submit_button('Send Message')
            if contact_submit:
                if not contact_name or not contact_email or not contact_message:
                    st.error('Please fill in all required fields.')
                else:
                    st.success('Thank you! Your message has been received. Ashish will get back to you soon.')
                    st.markdown('**Message summary:**')
                    st.write('Name:', contact_name)
                    st.write('Email:', contact_email)
                    st.write('Subject:', contact_subject)
                    st.write('Message:', contact_message)
        st.markdown('</div>', unsafe_allow_html=True)


def reports_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('## <span class="section-title">Reports</span>', unsafe_allow_html=True)
    st.markdown('Download structured reports and view project datasets.')
    st.markdown('</div>', unsafe_allow_html=True)

    users = load_users()
    patients = load_patients()
    medicines = load_medicines()
    metrics = get_dashboard_metrics()

    st.markdown('### Available Tables')
    st.markdown(
        '- User registry\n'
        '- Patient registry\n'
        '- Medicine catalog\n'
        '- Disease count table\n'
        '- Medicine indication summary'
    )

    st.markdown('#### 1. User registry')
    st.dataframe(users[['user_id', 'name', 'email', 'role']].reset_index(drop=True), use_container_width=True)
    st.markdown('#### 2. Patient registry')
    st.dataframe(patients.reset_index(drop=True), use_container_width=True)
    st.markdown('#### 3. Medicine catalog')
    st.dataframe(medicines.reset_index(drop=True), use_container_width=True)

    condition_df = pd.DataFrame.from_dict(metrics['disease_distribution'], orient='index', columns=['patient_count']).reset_index()
    condition_df.columns = ['condition', 'patient_count']
    st.markdown('#### 4. Disease count table')
    st.dataframe(condition_df, use_container_width=True)

    indication_counts = []
    for _, row in medicines.iterrows():
        for indication in str(row['indications']).split(';'):
            indication_counts.append({'indication': indication.strip(), 'medicine': row['name']})
    indication_summary = pd.DataFrame(indication_counts)
    st.markdown('#### 5. Medicine indication summary')
    st.dataframe(indication_summary, use_container_width=True)

    st.markdown('### Download Reports')
    _prepare_report_downloads(users, patients, medicines, metrics)


def page_footer():
    st.markdown('---')
    footer_col1, footer_col2 = st.columns([3, 1])
    with footer_col1:
        st.markdown(
            '**Healthcare Recommendation System**  \n'
            'Created by Ashish Vivek Singh.  \n'
            'Built for patient care, prediction, and personalized health guidance.')
    with footer_col2:
        st.markdown(
            '**Contact**  \n'
            'ashishviveksingh@gmail  \n'
            '8669115801')


def main():
    st.set_page_config(page_title='Healthcare Recommendation System', layout='wide', initial_sidebar_state='expanded')
    apply_custom_style()
    st.sidebar.title('Healthcare Recommendation System')
    st.sidebar.caption('Smart healthcare insights, personalized recommendations, and analytics.');
    st.sidebar.markdown('### Quick Links')
    st.sidebar.markdown('Use the menu above to navigate between charts, prediction, recommendations, and reports.')
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.user = None

    login_panel()
    if not st.session_state.logged_in:
        st.warning('Please login or sign up to continue.')
        return

    page = sidebar_navigation()
    if st.sidebar.button('Logout'):
        st.session_state.clear()
        st.experimental_rerun()

    if page == '🏠 Dashboard':
        dashboard_page()
    elif page == '🩺 Disease Prediction':
        disease_prediction_page()
    elif page == '💊 Medicine Recommendation':
        medicine_recommendation_page()
    elif page == '🤖 Personalized Recommendation':
        personalized_recommendation_page()
    elif page == '📊 Analytics':
        analytics_page()
    elif page == '📩 Contact':
        contact_page()
    elif page == '📁 Reports':
        reports_page()

    page_footer()


if __name__ == '__main__':
    main()
