# Smart Billing Data Extractor

A Flask-based web application to automate bill/invoice data extraction using Tesseract OCR. This tool accepts image and PDF files, extracts key fields via Regex, and generates structured output as an Excel spreadsheet or a PDF report.

## Prerequisites
1. **Python 3.8+** installed on your system.
2. **Tesseract OCR** installed on Windows:
   - Download the installer from: [UB-Mannheim Tesseract GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
   - Install it (the default path is usually `C:\Program Files\Tesseract-OCR\tesseract.exe`).
   - *Note: Ensure the Tesseract path in `app/ocr_engine.py` matches your installation path.*

## Setup Instructions

1. **Install Python Dependencies:**
   Open a terminal in the project directory and run:
   ```bash
   pip install -r requirements.txt
   ```

2. **Verify Tesseract Configuration:**
   If your Tesseract is installed somewhere else, open `app/ocr_engine.py` and modify this line:
   ```python
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

3. **Run the Application:**
   ```bash
   python main.py
   ```

4. **Access the App:**
   Open your browser and navigate to: [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Features
- Upload PDF, PNG, or JPG bills individually or in batches.
- Extracted Fields: Name, GST Number, Date, Invoice Number, Amount, CGST, SGST, Total.
- Export as Excel (`.xlsx`) and generated PDF reports.

## Project Structure
- `app/` - Python package containing OCR wrappers, parsers, and exporters.
- `static/` - CSS files for a sleek modern UI.
- `templates/` - HTML layout files.
- `uploads/` - Temporary storage for uploaded bills.
- `outputs/` - Generated `.xlsx` and `.pdf` files.
- `main.py` - Flask server endpoints.
"# SM_audit" 
