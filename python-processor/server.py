from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import os
import url_matcher  # Bizim yazdığımız modül

app = Flask(__name__)
CORS(app)  # Tarayıcıdan erişim izni (CORS)

UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'incorrectFile' not in request.files or 'correctFile' not in request.files:
        return jsonify({'error': 'Dosyalar eksik!'}), 400
        
    incorrect_file = request.files['incorrectFile']
    correct_file = request.files['correctFile']
    
    incorrect_col = request.form.get('incorrectColumn', 0)
    correct_col = request.form.get('correctColumn', 0)
    
    # Dosyaları pandas ile direkt oku (kaydetmeye gerek yok)
    try:
        # Excel dosyası olup olmadıklarını kontrol edebiliriz ama pandas halleder
        df_incorrect = pd.read_excel(incorrect_file, header=None)
        df_correct = pd.read_excel(correct_file, header=None)
        
        # url_matcher modülünü kullan
        results = url_matcher.process_data(df_incorrect, df_correct, incorrect_col, correct_col)
        
        return jsonify({
            'success': True, 
            'results': results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Sunucu 5000 portunda çalışıyor...")
    app.run(debug=True, port=5000)
