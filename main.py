import os
import json
import csv
import io
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory, jsonify, make_response
from functools import wraps
from werkzeug.utils import secure_filename
from app.parser import parse_billing_data, parse_output_template
from app.exporter import export_to_excel, export_output_to_excel, export_to_pdf

app = Flask(__name__)
app.secret_key = 'smart_billing_secret_key'

basedir = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
OUTPUT_FOLDER = os.path.join(basedir, 'outputs')
PARTIES_FILE = os.path.join(basedir, 'parties.json')
DATABASE = os.path.join(basedir, 'audit_history.db')

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def init_db():
    with sqlite3.connect(DATABASE) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS audit_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            audit_type TEXT NOT NULL,
            name TEXT,
            gst TEXT,
            date TEXT,
            invoice_number TEXT,
            amount REAL,
            cgst REAL,
            sgst REAL,
            igst REAL,
            total REAL,
            is_cancelled BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
    print("Database initialized.")

init_db()

for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

def load_parties():
    if os.path.exists(PARTIES_FILE):
        with open(PARTIES_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_parties(parties):
    with open(PARTIES_FILE, 'w') as f:
        json.dump(parties, f, indent=4)

def save_audit_entries(audit_type, entries):
    with sqlite3.connect(DATABASE) as conn:
        for entry in entries:
            conn.execute("""
                INSERT INTO audit_entries (audit_type, name, gst, date, invoice_number, amount, cgst, sgst, igst, total, is_cancelled, gst_type)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                audit_type,
                entry.get('Name'),
                entry.get('GST_Number'),
                entry.get('Date'),
                entry.get('Invoice_Number'),
                entry.get('Amount', 0.0),
                entry.get('CGST_9', 0.0),
                entry.get('SGST_9', 0.0),
                entry.get('IGST_18', 0.0),
                entry.get('Total_Amount', 0.0),
                entry.get('Is_Cancelled', False),
                entry.get('GST_Type', 'exclusive')
            ))
    print(f"Saved {len(entries)} {audit_type} entries to database.")

def get_records_for_month(audit_type, month_str):
    if not month_str or '-' not in month_str:
        return []
    year, month = month_str.split('-')
    search_pattern = f"%-{month}-{year}"
    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM audit_entries WHERE audit_type = ? AND date LIKE ?", (audit_type, search_pattern)).fetchall()
        
        def parse_date(date_str):
            try: return datetime.strptime(date_str, '%d-%m-%Y')
            except: return datetime.min
            
        def row_to_dict(r):
            total_gst = (r['cgst'] or 0) + (r['sgst'] or 0) + (r['igst'] or 0)
            
            # Convert DD-MM-YYYY to YYYY-MM-DD for <input type="date">
            formatted_date = ''
            if r['date'] and '-' in r['date']:
                parts = r['date'].split('-')
                if len(parts) == 3:
                    formatted_date = f"{parts[2]}-{parts[1]}-{parts[0]}"

            return {
                'Name': r['name'],
                'GST_Number': r['gst'],
                'Date': r['date'],
                'Formatted_Date': formatted_date,
                'Invoice_Number': r['invoice_number'],
                'Amount': r['amount'],
                'CGST_9': r['cgst'],
                'SGST_9': r['sgst'],
                'IGST_18': r['igst'],
                'Total_Gst': total_gst,
                'Total_Amount': r['total'],
                'Is_Cancelled': bool(r['is_cancelled']),
                'Bill_Type': 'igst' if r['igst'] and r['igst'] > 0 else 'cgst_sgst'
            }
        
        data = [row_to_dict(r) for r in rows]
        data.sort(key=lambda x: parse_date(x['Date']))
        return data

def get_total_for_month(audit_type, month_str):
    if not month_str or '-' not in month_str:
        return 0.0
    year, month = month_str.split('-')
    search_pattern = f"%-{month}-{year}"
    with sqlite3.connect(DATABASE) as conn:
        row = conn.execute("""
            SELECT SUM(cgst + sgst + igst) 
            FROM audit_entries 
            WHERE audit_type = ? 
            AND date LIKE ? 
            AND (is_cancelled IS NULL OR is_cancelled = 0)
        """, (audit_type, search_pattern)).fetchone()
        return row[0] if row and row[0] else 0.0

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == 'Signages Maker' and password == '09022017':
            session['username'] = username
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials. Please try again.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/', methods=['GET'])
@login_required
def home():
    parties = load_parties()
    stats = {
        'party_count': len(parties),
        'audit_month': session.get('audit_month', 'Not Selected'),
        'last_action': session.get('last_action', 'Ready')
    }
    return render_template('home.html', stats=stats, audit_month=session.get('audit_month', ''))

@app.route('/set_audit_month', methods=['POST'])
@login_required
def set_audit_month():
    data = request.json
    session['audit_month'] = data.get('month', '')
    return jsonify(success=True)

@app.route('/input_audit', methods=['GET'])
@login_required
def input_audit():
    audit_month = session.get('audit_month', '')
    records = get_records_for_month('input', audit_month)
    output_total = get_total_for_month('output', audit_month)
    return render_template('index.html', audit_month=audit_month, existing_records=records, output_total=output_total)

@app.route('/output_audit', methods=['GET'])
@login_required
def output_audit():
    audit_month = session.get('audit_month', '')
    records = get_records_for_month('output', audit_month)
    input_total = get_total_for_month('input', audit_month)
    return render_template('output_audit.html', audit_month=audit_month, existing_records=records, input_total=input_total)

@app.route('/parties', methods=['GET', 'POST'])
@login_required
def manage_parties():
    parties = load_parties()
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            name = request.form.get('party_name', '').strip()
            gst = request.form.get('party_gst', '').strip().upper()
            if name and gst:
                # Case-insensitive update
                lower_to_orig = {k.lower(): k for k in parties}
                if name.lower() in lower_to_orig:
                    parties[lower_to_orig[name.lower()]] = gst
                else:
                    parties[name] = gst
                save_parties(parties)
                session['last_action'] = f"Party '{name}' updated."
        elif action == 'delete':
            name = request.form.get('party_name', '').strip()
            if name in parties:
                del parties[name]
                save_parties(parties)
                session['last_action'] = f"Party '{name}' deleted."
        return redirect(url_for('manage_parties'))
    return render_template('parties.html', parties=parties)

@app.route('/export_parties')
@login_required
def export_parties():
    parties = load_parties()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Party Name', 'GST Number'])
    for name, gst in parties.items():
        writer.writerow([name, gst])
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=parties_export.csv"
    response.headers["Content-type"] = "text/csv"
    return response

@app.route('/process_batch', methods=['POST'])
@login_required
def process_batch():
    names = request.form.getlist('manual_name[]')
    gsts = request.form.getlist('manual_gst[]')
    dates = request.form.getlist('manual_date[]')
    invoices = request.form.getlist('manual_invoice[]')
    amounts = request.form.getlist('amount[]')
    gst_types = request.form.getlist('gst_type[]')
    bill_types = request.form.getlist('bill_type[]')
    save_party_flags = request.form.getlist('save_party[]')

    parties = load_parties()
    output_data = []

    for i in range(len(names)):
        name = names[i].strip()
        raw_gst = gsts[i].strip().upper()
        gst = '' if raw_gst == 'NULL' else raw_gst
        
        # Save party if requested
        if i < len(save_party_flags) and save_party_flags[i] == 'true' and name and gst:
            parties[name] = gst
            save_parties(parties)

        try: amt = float(amounts[i]) if amounts[i] else 0.0
        except: amt = 0.0
        
        is_inclusive = gst_types[i] == 'inclusive'
        bill_type = bill_types[i] # 'igst' or 'cgst_sgst'

        if is_inclusive:
            total = amt
            base = total / 1.18
        else:
            base = amt
            total = base * 1.18
        
        tax = total - base
        
        row = {
            'Name': name,
            'GST_Number': gst,
            'Date': dates[i],
            'Invoice_Number': invoices[i],
            'Amount': round(base, 2),
            'Total_Amount': round(total, 2),
            'GST_Type': gst_types[i]
        }
        
        if bill_type == 'igst':
            row['IGST_18'] = round(tax, 2)
            row['CGST_9'] = 0
            row['SGST_9'] = 0
        else:
            row['CGST_9'] = round(tax / 2, 2)
            row['SGST_9'] = round(tax / 2, 2)
            row['IGST_18'] = 0
            
        output_data.append(row)

    def get_sort_key(item):
        try:
            return datetime.strptime(item.get('Date', ''), '%Y-%m-%d')
        except ValueError:
            return datetime.max
            
    output_data.sort(key=get_sort_key)
    
    for item in output_data:
        try:
            date_obj = datetime.strptime(item.get('Date', ''), '%Y-%m-%d')
            item['Date'] = date_obj.strftime('%d-%m-%Y')
        except ValueError:
            pass
            
    session['last_action'] = f"Processed {len(output_data)} bills."
    
    # Clear existing month data to prevent duplicates
    audit_month = session.get('audit_month', '')
    if audit_month:
        year, month = audit_month.split('-')
        search_pattern = f"%-{month}-{year}"
        with sqlite3.connect(DATABASE) as conn:
            conn.execute("DELETE FROM audit_entries WHERE audit_type = 'input' AND date LIKE ?", (search_pattern,))
            
    save_audit_entries('input', output_data)
    output_path = export_to_excel(output_data, OUTPUT_FOLDER, filename="input.xlsx")
    return send_from_directory(OUTPUT_FOLDER, os.path.basename(output_path), as_attachment=True)

@app.route('/process_output_batch', methods=['POST'])
@login_required
def process_output_batch():
    names = request.form.getlist('manual_name[]')
    gsts = request.form.getlist('manual_gst[]')
    dates = request.form.getlist('manual_date[]')
    invoices = request.form.getlist('manual_invoice[]')
    amounts = request.form.getlist('amount[]')
    status_list = request.form.getlist('status[]')

    output_data = []
    for i in range(len(names)):
        # Handle cases where status_list might be shorter than names
        is_cancelled = False
        if i < len(status_list):
            is_cancelled = status_list[i] == 'cancelled'
            
        if is_cancelled:
            output_data.append({
                'Name': 'CANCELLED',
                'GST_Number': '-',
                'Invoice_Number': invoices[i],
                'Date': dates[i],
                'Is_Cancelled': True
            })
            continue

        try: amt = float(amounts[i]) if amounts[i] else 0.0
        except: amt = 0.0
        
        # Output is usually base for this specific user's template
        base = amt
        tax = base * 0.18
        total = base + tax
        
        raw_gst = gsts[i].strip().upper()
        gst = '' if raw_gst == 'NULL' else raw_gst
        
        output_data.append({
            'Name': names[i],
            'GST_Number': gst,
            'Date': dates[i],
            'Invoice_Number': invoices[i],
            'Amount': round(base, 2),
            'CGST_9': round(tax/2, 2),
            'SGST_9': round(tax/2, 2),
            'Total_Amount': round(total, 2),
            'Is_Cancelled': False
        })

    def get_sort_key(item):
        try:
            return datetime.strptime(item.get('Date', ''), '%Y-%m-%d')
        except ValueError:
            return datetime.max
            
    output_data.sort(key=get_sort_key)
    
    for item in output_data:
        try:
            date_obj = datetime.strptime(item.get('Date', ''), '%Y-%m-%d')
            item['Date'] = date_obj.strftime('%d-%m-%Y')
        except ValueError:
            pass
            
    session['last_action'] = f"Processed {len(output_data)} Output bills."
    
    # Clear existing month data to prevent duplicates
    audit_month = session.get('audit_month', '')
    if audit_month:
        year, month = audit_month.split('-')
        search_pattern = f"%-{month}-{year}"
        with sqlite3.connect(DATABASE) as conn:
            conn.execute("DELETE FROM audit_entries WHERE audit_type = 'output' AND date LIKE ?", (search_pattern,))
            
    save_audit_entries('output', output_data)
    output_path = export_output_to_excel(output_data, OUTPUT_FOLDER, filename="output.xlsx")
    return send_from_directory(OUTPUT_FOLDER, os.path.basename(output_path), as_attachment=True)

@app.route('/history')
@login_required
def history():
    return render_template('history.html')

@app.route('/api/history', methods=['POST'])
@login_required
def get_history():
    data = request.json
    month_val = data.get('month') # expected 'YYYY-MM'
    if not month_val:
        return jsonify({'input': [], 'output': []})
        
    year, month = month_val.split('-')
    # Filter by date string matching '%-MM-YYYY' because we stored them as DD-MM-YYYY
    # SQLite LIKE '%-MM-YYYY' will work
    search_pattern = f"%-{month}-{year}"
    
    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row
        
        # Get Input Data
        rows_input = conn.execute("SELECT * FROM audit_entries WHERE audit_type = 'input' AND date LIKE ?", (search_pattern,)).fetchall()
        # Get Output Data
        rows_output = conn.execute("SELECT * FROM audit_entries WHERE audit_type = 'output' AND date LIKE ?", (search_pattern,)).fetchall()
        
        def row_to_dict(r):
            return {
                'ID': r['id'],
                'Name': r['name'],
                'GST_Number': r['gst'],
                'Date': r['date'],
                'Invoice_Number': r['invoice_number'],
                'Amount': r['amount'],
                'CGST_9': r['cgst'],
                'SGST_9': r['sgst'],
                'IGST_18': r['igst'],
                'Total_Amount': r['total'],
                'Is_Cancelled': bool(r['is_cancelled'])
            }
            
        def parse_date(date_str):
            try:
                return datetime.strptime(date_str, '%d-%m-%Y')
            except:
                return datetime.min
                
        input_data = [row_to_dict(r) for r in rows_input]
        output_data = [row_to_dict(r) for r in rows_output]
        
        # Sort chronologically (ascending)
        input_data.sort(key=lambda x: parse_date(x['Date']))
        output_data.sort(key=lambda x: parse_date(x['Date']))

        return jsonify({
            'input': input_data,
            'output': output_data
        })

@app.route('/api/history/<int:record_id>', methods=['DELETE'])
@login_required
def delete_history_record(record_id):
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("DELETE FROM audit_entries WHERE id = ?", (record_id,))
    return jsonify({"status": "success"})

@app.route('/api/history/<int:record_id>', methods=['PUT'])
@login_required
def update_history_record(record_id):
    data = request.json
    try:
        date = data.get('date')
        name = data.get('name')
        gst = data.get('gst')
        invoice_number = data.get('invoice_number')
        amount = float(data.get('amount'))
        
        with sqlite3.connect(DATABASE) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT audit_type, igst FROM audit_entries WHERE id = ?", (record_id,)).fetchone()
            if not row:
                return jsonify({"status": "error", "message": "Record not found"}), 404
                
            # Keep the same taxation structure as the original entry
            if row['igst'] and float(row['igst']) > 0:
                cgst = 0.0
                sgst = 0.0
                igst = amount * 0.18
            else:
                cgst = amount * 0.09
                sgst = amount * 0.09
                igst = 0.0
                
            total = amount + cgst + sgst + igst
                
            conn.execute("""
                UPDATE audit_entries 
                SET date = ?, name = ?, gst = ?, invoice_number = ?, amount = ?, cgst = ?, sgst = ?, igst = ?, total = ?
                WHERE id = ?
            """, (date, name, gst, invoice_number, amount, cgst, sgst, igst, total, record_id))
            
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/parties')
@login_required
def get_parties():
    return jsonify(load_parties())

if __name__ == '__main__':
    # Use the port assigned by Render, default to 5000 for local dev
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
