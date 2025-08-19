import os
from flask import Flask, request, jsonify, send_from_directory
from pipeline import run_full_analyzes
import logging

# logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Flask initialization
app = Flask(__name__)

# Making directory for output files
OUTPUT_DIR = 'output'
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

@app.route('/')
def index():
    """The main page that check is API works."""
    return "<h1>API for reviews analyzes from Apple App Store is work!</h1><p>Please use endpoint /analyze to get detailed analyze.</p>"

@app.route('/analyze', methods=['POST'])
def analyze_reviews():
    """
    The main endpoint for analyzing reviews from Apple App Store.
    Accept  JSON with app_name, app_id and country.
    """
    if not request.json:
        return jsonify({"error": "Invalid input, JSON payload required"}), 400

    app_name = request.json.get('app_name')
    app_id = request.json.get('app_id')
    country = request.json.get('country', 'us') # USA as default

    if not all([app_name, app_id]):
        return jsonify({"error": "Missing required fields: app_name and app_id"}), 400

    logging.info(f"Analyze is started: {app_name} (ID: {app_id}), country: {country}")

    try:
        # Launch analyzes
        analyzes_results = run_full_analyzes(app_name, app_id, country)
        logging.info(f"Analyze for {app_name} fully ended.")
        return jsonify(analyzes_results)
    except Exception as e:
        logging.error(f"Error during analyzes for{app_name}: {e}", exc_info=True)
        return jsonify({"error": "An internal error occurred", "details": str(e)}), 500

@app.route('/download/<path:filename>', methods=['GET'])
def download_file(filename):
    """
    Endpoint for downloading generated files (graphs, CSV).
    """
    logging.info(f"File upload request: {filename}")
    return send_from_directory(OUTPUT_DIR, filename, as_attachment=True)

if __name__ == '__main__':
    # Run app
    app.run(debug=True, port=5001)
