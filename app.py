from flask import Flask, render_template_string, request, send_file
import pandas as pd
import io

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Data Redundancy Removal System</title>
    <style>
        body {
            font-family: Arial;
            background: #eef2f7;
            text-align: center;
            padding: 40px;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 12px;
            max-width: 700px;
            margin: auto;
        }
        button {
            background: #2563eb;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
        }
        table {
            margin: 20px auto;
            border-collapse: collapse;
        }
        td, th {
            border: 1px solid #ccc;
            padding: 8px;
        }
    </style>
</head>
<body>
<div class="container">
    <h1>Data Redundancy Removal System</h1>
    <h3>Upload CSV File</h3>
    <form method="POST" enctype="multipart/form-data">
        <input type="file" name="file" accept=".csv" required>
        <br><br>
        <button type="submit">Remove Duplicates</button>
    </form>

    {% if message %}
        <h3>{{ message }}</h3>
        <p>Original Records: {{ original }}</p>
        <p>Duplicate Records: {{ duplicates }}</p>
        <p>Clean Records: {{ clean }}</p>
        <a href="/download">Download Clean CSV</a>
    {% endif %}
</div>
</body>
</html>
"""

cleaned_file = None


@app.route("/", methods=["GET", "POST"])
def home():
    global cleaned_file

    if request.method == "POST":
        file = request.files.get("file")

        if not file or not file.filename.endswith(".csv"):
            return "Please upload a CSV file."

        df = pd.read_csv(file)

        original = len(df)
        df = df.drop_duplicates()
        clean = len(df)
        duplicates = original - clean

        output = io.BytesIO()
        df.to_csv(output, index=False)
        output.seek(0)

        cleaned_file = output.getvalue()

        return render_template_string(
            HTML,
            message="Duplicate data removed successfully!",
            original=original,
            duplicates=duplicates,
            clean=clean
        )

    return render_template_string(HTML)


@app.route("/download")
def download():
    if cleaned_file is None:
        return "Please upload a CSV file first."

    return send_file(
        io.BytesIO(cleaned_file),
        as_attachment=True,
        download_name="cleaned_data.csv",
        mimetype="text/csv"
    )


if __name__ == "__main__":
    print("Flask server starting...")
    app.run(host="127.0.0.1", port=5000, debug=True)