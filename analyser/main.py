import os
from flask import Flask, request, render_template_string, jsonify
import PyPDF2
from werkzeug.utils import secure_filename

# -------------------- Flask Setup --------------------
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# -------------------- Resume Analysis (Dummy for now) --------------------
def analyse_resume_gemini(resume_content, job_description):
    """
    Dummy analysis function.
    Replace this with Gemini API or any AI model call.
    """
    return {
        "match_score": "80/100",
        "missing_skills": ["Django", "REST API"],
        "suggestions": ["Add Django experience", "Highlight REST API projects"],
        "summary": f"Resume analyzed for job: {job_description}"
    }

# -------------------- PDF Text Extraction --------------------
def extract_text_from_resume(pdf_path):
    text = ""
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() or ""
    return text.strip()

# -------------------- Routes --------------------
@app.route("/")
def home():
    # Simple HTML page with upload form
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Resume Analyzer</title>
        <style>
            body { font-family: Arial, sans-serif; background: #f9f9f9; padding: 30px; }
            .container { max-width: 600px; margin: auto; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 0 10px #ccc; }
            input, textarea { width: 100%; padding: 10px; margin: 10px 0; }
            button { padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; }
            pre { background: #f1f1f1; padding: 15px; border-radius: 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Resume Analyzer</h2>
            <form id="resumeForm" enctype="multipart/form-data">
                <label>Upload Resume (PDF only):</label>
                <input type="file" name="resume" required>
                <label>Job Description:</label>
                <textarea name="job_description" rows="4" required></textarea>
                <button type="submit">Analyze</button>
            </form>
            <h3>Result:</h3>
            <pre id="result">No result yet...</pre>
        </div>

        <script>
            document.getElementById("resumeForm").onsubmit = async (e) => {
                e.preventDefault();
                let formData = new FormData(e.target);

                let response = await fetch("/api/analyze", {
                    method: "POST",
                    body: formData
                });

                let result = await response.json();
                document.getElementById("result").textContent = JSON.stringify(result, null, 2);
            };
        </script>
    </body>
    </html>
    """)

@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    resume_file = request.files.get("resume")
    job_description = request.form.get("job_description")

    if not resume_file or not job_description:
        return jsonify({"error": "Missing resume or job description"}), 400

    # Validate file
    if resume_file.mimetype != "application/pdf":
        return jsonify({"error": "Only PDF files are supported"}), 400

    # Save resume safely
    filename = secure_filename(resume_file.filename)
    pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    resume_file.save(pdf_path)

    try:
        resume_content = extract_text_from_resume(pdf_path)
    except Exception as e:
        return jsonify({"error": f"Failed to read PDF: {str(e)}"}), 500

    # Run analysis
    analysis = analyse_resume_gemini(resume_content, job_description)

    return jsonify({
        "status": "success",
        "data": {
            "resume_text": resume_content,
            "job_description": job_description,
            "analysis": analysis
        }
    })

# -------------------- Run Flask App --------------------
if __name__ == "__main__":
    app.run(debug=True)


