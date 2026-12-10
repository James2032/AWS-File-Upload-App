
import boto3
from flask import Flask, request, redirect, url_for
from werkzeug.utils import secure_filename
from markupsafe import escape

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

s3 = boto3.client("s3", region_name="us-east-1")
bucket_name = "jamshed-file-upload-app"
folder = "project-uploads/"

@app.route("/", methods=["GET", "POST"])
def home():
    message = ""

    if request.method == "POST":
        file = request.files.get("file")

        if file and file.filename:
            filename = secure_filename(file.filename)

            if filename:
                try:
                    s3.upload_fileobj(file, bucket_name, folder + filename)
                    message = f"{filename} uploaded successfully!"
                except Exception:
                    app.logger.exception("Upload failed")
                    message = "Upload failed."
        else:
            message = "Please select a file."

    files_html = ""

    try:
        response = s3.list_objects_v2(
            Bucket=bucket_name,
            Prefix=folder
        )

        for obj in response.get("Contents", []):
            filename = obj["Key"].removeprefix(folder)

            if filename:
                files_html += f"""
                <li>
                    {escape(filename)}
                    <form action="/delete" method="POST">
                        <input type="hidden" name="filename"
                               value="{escape(filename)}">
                        <button class="delete-btn" type="submit">Delete</button>
                    </form>
                </li>
                """

    except Exception:
        app.logger.exception("Could not list files")
        files_html = "<li>Could not load files.</li>"

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>AWS File Upload Website</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">

        <style>
            body {{
                font-family: Arial, sans-serif;
                background-color: #f4f4f4;
                color: #333;
                margin: 0;
                padding: 20px;
            }}

            .container {{
                max-width: 700px;
                margin: 30px auto;
            }}

            h1 {{
                text-align: center;
                margin-bottom: 30px;
            }}

            h2 {{
                margin-top: 0;
            }}

            .section {{
                background-color: white;
                padding: 20px;
                margin-bottom: 20px;
                border: 1px solid #ddd;
                border-radius: 6px;
            }}

            input[type="file"] {{
                display: block;
                margin-bottom: 10px;
                max-width: 100%;
            }}

            button {{
                color: white;
                padding: 8px 15px;
                border: none;
                border-radius: 4px;
                cursor: pointer;
            }}

            .upload-btn {{
                background-color: #3678bc;
            }}

            .delete-btn {{
                background-color: #d9534f;
            }}

            button:hover {{
                opacity: 0.85;
            }}

            ul {{
                list-style: none;
                padding: 0;
            }}

            li {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 15px;
                padding: 12px 0;
                border-bottom: 1px solid #ddd;
                overflow-wrap: anywhere;
            }}

            .file-limit {{
                font-size: 13px;
                color: #666;
            }}

            .message {{
                font-weight: bold;
            }}
        </style>
    </head>

    <body>
        <div class="container">

            <h1>My AWS File Upload Website</h1>

            <div class="section">
                <h2>Upload a File</h2>

                <p>Select a file to upload to Amazon S3.</p>

                <form method="POST" enctype="multipart/form-data">
                    <input type="file" name="file" required>

                    <p class="file-limit">Maximum upload request size: 5 MB</p>

                    <button class="upload-btn" type="submit">
                        Upload to S3
                    </button>
                </form>

                <p class="message">{escape(message)}</p>
            </div>

            <div class="section">
                <h2>Uploaded Files</h2>
                <ul>{files_html or "<li>No files uploaded yet.</li>"}</ul>
            </div>

        </div>
    </body>
    </html>
    """

@app.route("/delete", methods=["POST"])
def delete_file():
    filename = request.form.get("filename", "")

    if not filename or secure_filename(filename) != filename:
        return "Invalid filename", 400

    try:
        s3.delete_object(
            Bucket=bucket_name,
            Key=folder + filename
        )
    except Exception:
        app.logger.exception("Delete failed")
        return "Could not delete file", 500

    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
