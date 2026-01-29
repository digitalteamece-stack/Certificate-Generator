import os
import secrets
import json
import io
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, session, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
from supabase import create_client, Client

from utils.data_handler import validate_excel_bytes, find_student_bytes
from utils.image_generator import generate_certificate_from_image

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", secrets.token_hex(24))

# Initialize Supabase
URL = os.getenv("SUPABASE_URL")
KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(URL, KEY)

# Buckets
BUCKET_TEMPLATES = "templates"
BUCKET_DATA = "data"

# Rate Limiter
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# Auth Decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form.get('password')
        if password == os.getenv("ADMIN_PASSWORD"):
            session['is_admin'] = True
            return redirect(url_for('admin_designer'))
        else:
            flash('Invalid password', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('is_admin', None)
    return redirect(url_for('login'))

@app.route('/admin')
@admin_required
def admin_designer():
    # Fetch existing layout and background if possible
    layout = {}
    try:
        response = supabase.storage.from_(BUCKET_TEMPLATES).download("layout.json")
        layout = json.loads(response)
    except:
        pass
    
    return render_template('admin_designer.html', layout=layout)

@app.route('/api/upload-template', methods=['POST'])
@admin_required
def upload_template():
    if 'template' not in request.files:
        return jsonify({"error": "No file"}), 400
    
    file = request.files['template']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    try:
        file_bytes = file.read()
        # Upload to Supabase Storage
        supabase.storage.from_(BUCKET_TEMPLATES).upload(
            path="background.png",
            file=file_bytes,
            file_options={"upsert": "true", "content-type": file.content_type}
        )
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/save-layout', methods=['POST'])
@admin_required
def save_layout():
    try:
        layout_data = request.json
        json_bytes = json.dumps(layout_data).encode('utf-8')
        
        supabase.storage.from_(BUCKET_TEMPLATES).upload(
            path="layout.json",
            file=json_bytes,
            file_options={"upsert": "true", "content-type": "application/json"}
        )
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/upload-data', methods=['POST'])
@admin_required
def upload_data():
    if 'participants' not in request.files:
        return jsonify({"error": "No file"}), 400
    
    file = request.files['participants']
    file_bytes = file.read()
    
    valid, message = validate_excel_bytes(file_bytes)
    if not valid:
        return jsonify({"error": message}), 400

    try:
        supabase.storage.from_(BUCKET_DATA).upload(
            path="participants.xlsx",
            file=file_bytes,
            file_options={"upsert": "true", "content-type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}
        )
        return jsonify({"success": True, "message": message})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/')
def student_index():
    return render_template('student_form.html')

@app.route('/download', methods=['POST'])
@limiter.limit("10 per minute")
def download_certificate():
    reg_no = request.form.get('reg_no')
    if not reg_no:
        flash("Register Number is required.", "danger")
        return redirect(url_for('student_index'))

    try:
        # 1. Fetch data from Supabase
        excel_bytes = supabase.storage.from_(BUCKET_DATA).download("participants.xlsx")
        found, name = find_student_bytes(excel_bytes, reg_no)
        
        if not found:
            flash("Register Number not found in participant list.", "danger")
            return redirect(url_for('student_index'))

        # 2. Fetch template & layout
        bg_bytes = supabase.storage.from_(BUCKET_TEMPLATES).download("background.png")
        layout_json = supabase.storage.from_(BUCKET_TEMPLATES).download("layout.json")
        layout_config = json.loads(layout_json)

        # 3. Generate PDF
        pdf_stream = generate_certificate_from_image(bg_bytes, layout_config, name)
        
        return send_file(
            pdf_stream,
            as_attachment=True,
            download_name=f"Certificate_{reg_no}.pdf",
            mimetype='application/pdf'
        )
    except Exception as e:
        print(f"Download Error: {e}")
        flash("Certificate template or participant list not yet configured by admin.", "warning")
        return redirect(url_for('student_index'))

@app.route('/api/serve-template')
@admin_required
def serve_template():
    try:
        bg_bytes = supabase.storage.from_(BUCKET_TEMPLATES).download("background.png")
        # Determine mimetype from file (assuming png/jpg)
        return send_file(io.BytesIO(bg_bytes), mimetype='image/png')
    except:
        return abort(404)

if __name__ == '__main__':
    app.run(debug=True)
