import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from parser import ResumeParser
from analyzer import ResumeAnalyzer

app = Flask(__name__)
CORS(app)

parser = ResumeParser()
analyzer = ResumeAnalyzer()

UPLOAD_FOLDER = './uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/api/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return jsonify({'error': 'No resume file uploaded'}), 400

    file = request.files['resume']
    target_role = request.form.get('target_role', 'data_analyst')

    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    try:
        parsed_data = parser.parse(file_path)
        result = analyzer.analyze(parsed_data, target_role=target_role)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)