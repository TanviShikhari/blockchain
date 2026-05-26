from datetime import datetime
from PyPDF2 import PdfReader

from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.metrics.pairwise import cosine_similarity
from flask import Flask, render_template, request
import hashlib
import os

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'

uploaded_texts = []

def calculate_similarity(text1, text2):

    vectorizer = TfidfVectorizer()

    vectors = vectorizer.fit_transform(
        [text1, text2]
    )

    similarity = cosine_similarity(
        vectors
    )[0][1]

    return round(similarity * 100, 2)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

uploaded_files = []

@app.route('/')
def home():
    return render_template(
        'index.html',
        files=uploaded_files
    )

@app.route('/upload', methods=['POST'])

def upload():

    file = request.files['paper']

    filename = file.filename

    file_path = os.path.join(
        app.config['UPLOAD_FOLDER'],
        filename
    )

    file.save(file_path)

    uploaded_files.append(filename)

    # Read PDF text
    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        text += page.extract_text()

    plagiarism = 0

    # Compare with previous uploads
    for old_text in uploaded_texts:

        similarity = calculate_similarity(
            text,
            old_text
        )

        if similarity > plagiarism:
            plagiarism = similarity

    uploaded_texts.append(text)

    # Generate SHA256 hash
    with open(file_path, 'rb') as f:
        file_data = f.read()

        paper_hash = hashlib.sha256(
        file_data
    ).hexdigest()

    if plagiarism < 20:
        status = "Original Content"

    elif plagiarism < 50:
        status = "Moderate Similarity"

    else:
        status = "Possible Plagiarism"

    upload_time = datetime.now().strftime(
        "%d-%m-%Y %I:%M %p"
    )    
    return render_template(
        'result.html',
        filename=filename,
        paper_hash=paper_hash,
        files=uploaded_files,
        plagiarism=plagiarism,
        status=status,
        upload_time=upload_time
    )

if __name__ == '__main__':
    app.run(debug=True)