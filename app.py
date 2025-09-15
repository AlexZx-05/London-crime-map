from flask import Flask, render_template, jsonify
import pandas as pd

app = Flask(__name__)

# Load crime data
crime_data = pd.read_csv(r"C:\Users\sharm\OneDrive\Desktop\Machine learning\Gyaneshwar sir\Data\2023-01-city-of-london-street (1).csv")

# Fill missing values (optional)
crime_data.fillna({'Crime ID': 'Unknown', 'Month': 'Unknown', 'Reported by': 'Unknown', 'Location': 'Unknown'}, inplace=True)

# Count crimes per location + type
crime_count = crime_data.groupby(
    ['Crime ID', 'Month', 'Reported by', 'Location', 'Crime type', 'Latitude', 'Longitude']
).size().reset_index(name='Count')

# Define safety (e.g., <5 crimes in that location-type combination)
crime_count['Safety'] = crime_count['Count'].apply(lambda x: 'Safe' if x < 5 else 'Unsafe')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/crime_data')
def crime_data_route():
    # Include all fields required by frontend
    fields = ['Crime ID', 'Month', 'Reported by', 'Location', 'Crime type', 'Latitude', 'Longitude', 'Count', 'Safety']
    crime_json = crime_count[fields].to_dict(orient='records')
    return jsonify(crime_json)

# Additional endpoints for engagement (optional)
@app.route('/stats')
def crime_stats():
    """Return summary statistics"""
    total_crimes = len(crime_data)
    safe_count = len(crime_count[crime_count['Safety'] == 'Safe'])
    unsafe_count = len(crime_count[crime_count['Safety'] == 'Unsafe'])
    top_crimes = crime_data['Crime type'].value_counts().head(5).to_dict()
    return jsonify({
        'total_crimes': total_crimes,
        'safe_count': safe_count,
        'unsafe_count': unsafe_count,
        'top_crimes': top_crimes
    })

@app.route('/crime_types')
def crime_types():
    """Return unique crime types for frontend filter"""
    types = crime_data['Crime type'].dropna().unique().tolist()
    return jsonify(types)

if __name__ == '__main__':
    app.run(debug=True)
