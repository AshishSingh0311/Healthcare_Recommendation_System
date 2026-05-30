def recommend_medicines(disease, medicines_df):
    disease_key = str(disease).strip().lower()
    if medicines_df is None or medicines_df.empty:
        return []

    matches = medicines_df[medicines_df['indications'].str.lower().str.contains(disease_key, na=False)]
    recommendations = []
    for _, row in matches.iterrows():
        recommendations.append({
            'medicine_id': row.get('medicine_id', ''),
            'name': row.get('name', ''),
            'dosage': row.get('dosage', 'Follow physician instructions'),
            'precautions': row.get('precautions', 'Consult a doctor before use'),
            'side_effects': row.get('side_effects', 'No data available')
        })

    if not recommendations:
        return [{
            'medicine_id': None,
            'name': 'Consult a physician',
            'dosage': 'N/A',
            'precautions': 'Visit a doctor for a personalized prescription',
            'side_effects': 'N/A'
        }]

    return recommendations
