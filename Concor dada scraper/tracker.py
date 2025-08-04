from flask import Flask, render_template, request, send_file
import pandas as pd
from scraper import fetch_status
import os
from datetime import datetime

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        container_numbers = []

        # Get CSV upload
        if 'csv_file' in request.files:
            file = request.files['csv_file']
            if file and file.filename != '':
                file_path = os.path.join(UPLOAD_FOLDER, file.filename)
                file.save(file_path)
                df = pd.read_csv(file_path)
                container_numbers = df.iloc[:, 0].dropna().astype(str).tolist()

        # Get manual input
        if request.form.get('container_no'):
            container_no = request.form.get('container_no').strip()
            if container_no:
                container_numbers.append(container_no)

        if container_numbers:
            # Call scraper
            result = fetch_status(container_numbers)
            df_result = pd.DataFrame(result)
            output_file = os.path.join(
                UPLOAD_FOLDER,
                f"result_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
            )
            df_result.to_csv(output_file, index=False)

            return render_template(
                'index.html',
                tables=df_result.to_html(index=False, classes='data-table'),
                file=output_file
            )

    # GET or empty POST
    return render_template('index.html')


@app.route('/download')
def download():
    file = request.args.get('file')
    return send_file(file, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True)
