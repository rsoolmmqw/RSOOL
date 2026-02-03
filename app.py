from flask import Flask, request, jsonify, send_file, render_template_string
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
import os
import datetime
import json
from pathlib import Path

app = Flask(__name__)
app.config['SECRET_KEY'] = 'Rsool1388Secret!'
app.config['UPLOAD_FOLDER'] = '/tmp/uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
CORS(app)

# ساخت پوشه‌ها
Path('/tmp/uploads').mkdir(parents=True, exist_ok=True)
Path('/tmp/data').mkdir(parents=True, exist_ok=True)

GROUP_PASSWORD = generate_password_hash("Rsool.1388")
FILES_DB = '/tmp/data/files.json'

def load_files():
    try:
        if os.path.exists(FILES_DB):
            with open(FILES_DB, 'r', encoding='utf-8') as f:
                return json.load(f)
    except:
        pass
    return []

def save_files(files):
    try:
        with open(FILES_DB, 'w', encoding='utf-8') as f:
            json.dump(files, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error: {e}")

@app.route('/')
def home():
    html = '''<!DOCTYPE html>
<html dir="rtl" lang="fa">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🚀 سرور گروه فعال</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: Tahoma, Arial;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .box {
            background: white;
            border-radius: 20px;
            padding: 50px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.4);
            text-align: center;
            max-width: 600px;
            width: 100%;
        }
        h1 {
            color: #333;
            font-size: 2.5em;
            margin: 20px 0;
        }
        .emoji { font-size: 5em; }
        .status {
            background: linear-gradient(135deg, #4caf50, #45a049);
            color: white;
            padding: 20px;
            border-radius: 15px;
            margin: 25px 0;
            font-size: 1.3em;
            font-weight: bold;
        }
        .info {
            background: #f8f9fa;
            padding: 25px;
            border-radius: 15px;
            margin: 20px 0;
        }
        .info p {
            margin: 12px 0;
            font-size: 1.1em;
            color: #555;
        }
        code {
            background: #2d3748;
            color: #4caf50;
            padding: 8px 15px;
            border-radius: 8px;
            font-family: 'Courier New', monospace;
            font-size: 1.1em;
        }
        .footer {
            margin-top: 30px;
            color: #888;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="box">
        <div class="emoji">🎉</div>
        <h1>سرور با موفقیت راه‌اندازی شد!</h1>
        <div class="status">✅ آماده دریافت و ارسال فایل</div>
        <div class="info">
            <p><strong>🔐 رمز گروه:</strong> <code>Rsool.1388</code></p>
            <p><strong>📁 تعداد فایل‌ها:</strong> <code>''' + str(len(load_files())) + '''</code></p>
            <p><strong>⚡ وضعیت:</strong> <span style="color: #4caf50;">آنلاین</span></p>
            <p><strong>🌐 سرویس:</strong> Koyeb Cloud</p>
        </div>
        <div class="footer">
            برای استفاده، این آدرس را در اپلیکیشن موبایل خود وارد کنید
        </div>
    </div>
</body>
</html>'''
    return render_template_string(html)

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        username = data.get('username', '')
        password = data.get('password', '')
        
        if check_password_hash(GROUP_PASSWORD, password):
            return jsonify({
                'success': True,
                'username': username,
                'message': f'خوش آمدید {username}!'
            })
        else:
            return jsonify({
                'success': False,
                'message': '❌ رمز اشتباه است!'
            })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'فایلی انتخاب نشده'}), 400
        
        file = request.files['file']
        username = request.form.get('username', 'ناشناس')
        
        if file and file.filename:
            filename = secure_filename(file.filename)
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            unique_filename = f"{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            
            file_info = {
                'id': timestamp,
                'original_name': file.filename,
                'filename': unique_filename,
                'uploader': username,
                'date': datetime.datetime.now().strftime('%Y/%m/%d'),
                'time': datetime.datetime.now().strftime('%H:%M:%S'),
                'size': os.path.getsize(filepath),
                'type': file.content_type or 'application/octet-stream'
            }
            
            files = load_files()
            files.append(file_info)
            save_files(files)
            
            return jsonify({
                'success': True,
                'message': '✅ فایل با موفقیت آپلود شد!',
                'file': file_info
            })
        
        return jsonify({'success': False, 'error': 'خطا در آپلود فایل'}), 400
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/files', methods=['GET'])
def get_files():
    try:
        files = load_files()
        return jsonify({
            'success': True,
            'files': files,
            'count': len(files)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/download/<filename>')
def download_file(filename):
    try:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            return jsonify({'error': 'فایل یافت نشد'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete/<file_id>', methods=['DELETE'])
def delete_file(file_id):
    try:
        files = load_files()
        updated_files = []
        deleted = False
        
        for file in files:
            if file['id'] == file_id:
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], file['filename'])
                if os.path.exists(filepath):
                    os.remove(filepath)
                deleted = True
            else:
                updated_files.append(file)
        
        if deleted:
            save_files(updated_files)
            return jsonify({'success': True, 'message': 'فایل حذف شد'})
        else:
            return jsonify({'success': False, 'message': 'فایل یافت نشد'}), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/test')
def test():
    return jsonify({
        'status': 'OK',
        'service': 'Koyeb Cloud',
        'time': datetime.datetime.now().isoformat(),
        'message': '✅ سرور در حال اجراست!'
    })

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=False)
