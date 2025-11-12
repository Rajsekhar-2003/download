"""
Simple Flask Video Downloader
Supports: YouTube, Facebook, Instagram

Requirements:
    pip install flask yt-dlp

Run:
    python app.py
    Then open http://127.0.0.1:5000 in your browser
"""

from flask import Flask, render_template_string, request, send_file, redirect, url_for, flash
import os
import tempfile
from yt_dlp import YoutubeDL
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "your-secret-key"  # Change this for production

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>🎥 Video Downloader</title>
    <style>
        body { font-family: Arial; background: #f4f6f9; text-align: center; padding-top: 50px; }
        .box { background: #fff; padding: 30px; border-radius: 10px; display: inline-block; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        input[type=text] { width: 300px; padding: 10px; border: 1px solid #ccc; border-radius: 5px; }
        button { padding: 10px 20px; background: #007bff; border: none; color: #fff; border-radius: 5px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .msg { margin-top: 15px; color: red; }
    </style>
</head>
<body>
    <div class="box">
        <h2>📥 Download Video</h2>
        <form method="POST" action="/download">
            <input type="text" name="url" placeholder="Enter video URL..." required><br><br>
            <button type="submit">Download</button>
        </form>
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                <div class="msg">{{ messages[0] }}</div>
            {% endif %}
        {% endwith %}
        <p style="margin-top:20px; color:#555;">Supports: YouTube, Facebook, Instagram</p>
    </div>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/download", methods=["POST"])
def download_video():
    url = request.form.get("url")
    if not url:
        flash("Please enter a valid video URL!")
        return redirect(url_for("index"))

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            ydl_opts = {
                "outtmpl": os.path.join(tmpdir, "%(title)s.%(ext)s"),
                "format": "best",
                "quiet": True
            }
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

            safe_name = secure_filename(os.path.basename(filename))
            return send_file(filename, as_attachment=True, download_name=safe_name)

    except Exception as e:
        print(e)
        flash("Download failed! Please check the URL or try another video.")
        return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
