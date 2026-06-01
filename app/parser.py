import re

def parse_output_template(text):
    """
    Parses output bills using sequential flow text.
    """
    data = {
        'Name': 'Not Found',
        'GST_Number': 'Not Found',
        'Date': 'Not Found',
        'Invoice_Number': 'Not Found',
        'Amount': '0.00',
        'CGST_9': '0.00',
        'SGST_9': '0.00',
        'Total_Amount': '0.00'
    }
    
    # 1. Invoice Number
    inv_match = re.search(r'(?i)invoice\s*no\.?[\s:]*([A-Za-z0-9-]+)', text)
    if inv_match:
        data['Invoice_Number'] = inv_match.group(1).strip()
        
    # 2. Date
    date_match = re.search(r'\b(\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4})\b', text)
    if date_match:
        data['Date'] = date_match.group(1)
        
    # 3. Name
    # Specifically "Name : S.R Fashion" under "Buyer"
    name_match = re.search(r'(?i)name\s*[:\-]?\s*(.+)', text)
    if name_match:
        name_val = name_match.group(1).strip()
        if 'state' not in name_match.group(0).lower() and name_val:
            # Drop trailing spaces and other columns if layout leaked
            data['Name'] = re.split(r'\s{2,}', name_val)[0]
            
    # 3b. Fallback Name
    if data['Name'] == 'Not Found':
        match = re.search(r'(?i)(?:buyer[\s\n]*name|billed to|customer[\s\n]*name)\s*[:\-]?\s*([A-Za-z0-9\s\.\&]+)', text)
        if match:
            data['Name'] = match.group(1).split('\n')[0].strip()

    # 4. GSTIN
    # Grab the last GSTIN found to get the buyer's (seller's is at top)
    gsts = re.findall(r'\b[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][0-9A-Z]Z[0-9A-Z]\b', text)
    if len(gsts) > 1:
        data['GST_Number'] = gsts[-1]
    elif gsts:
        data['GST_Number'] = gsts[0]

    # 5. Amount (Total)
    total_matches = re.findall(r'(?im)^.*(?<!grand )total.*?([\d\.,]+)\s*$', text.replace('  ', ' '))
    if total_matches:
        data['Amount'] = total_matches[0].replace(',', '.')
    else:
        # Fallback if it's on the same flow line
        total_matches = re.search(r'(?i)(?<!grand )total\s+([\d\.,]+)', text)
        if total_matches:
            data['Amount'] = total_matches.group(1).replace(',', '.')

    # 6. CGST/SGST
    cgst_matches = re.search(r'(?im)^.*cgst\s+.*?([\d\.,]+)\s*$', text)
    if cgst_matches:
        data['CGST_9'] = cgst_matches.group(1).replace(',', '.')
    sgst_matches = re.search(r'(?im)^.*sgst\s+.*?([\d\.,]+)\s*$', text)
    if sgst_matches:
        data['SGST_9'] = sgst_matches.group(1).replace(',', '.')
        
    return data

def parse_billing_data(text):
    """
    Parses OCR extracted text and returns a dictionary of extracted fields.
    Handles minor variations using regex.
    """
    data = {
        'Name': 'Not Found',
        'GST_Number': 'Not Found',
        'Date': 'Not Found',
        'Invoice_Number': 'Not Found',
        'Amount': '0.00',
        'CGST_9': '0.00',
        'SGST_9': '0.00',
        'Total_Amount': '0.00'
    }
    
    # 1. GST Number
    gst_match = re.search(r'\b(\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1})\b', text)
    if gst_match:
        data['GST_Number'] = gst_match.group(1)
        
    # 2. Date
    date_match = re.search(r'\b(\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4})\b', text)
    if date_match:
        data['Date'] = date_match.group(1)
        
    # 3. Invoice Number
    inv_match = re.search(r'(?i)\b(?:inv|invoice)\b\s*(?:no|num|#|number)?\s*[:.-]?\s*([A-Z0-9-]+)\b', text)
    if inv_match:
        data['Invoice_Number'] = inv_match.group(1).strip()
        
    # 4. Name (Heuristic: Look for explicitly labeled Buyer/Customer Names first)
    name_found = False
    
    # Match specific standard labels for the buyer
    match = re.search(r'(?i)(?:buyer[\s\n]*name|billed to|customer[\s\n]*name|name)\s*[:\-]?\s*([A-Za-z0-9\s\.\&]+)', text)
    if match:
        extracted = match.group(1).strip()
        # Clean up if it grabbed into the next line
        extracted = extracted.split('\n')[0].strip()
        if len(extracted) > 2 and not any(bad in extracted.lower() for bad in ['rupees', 'amount']):
            data['Name'] = extracted
            name_found = True

    if not name_found:
        # Simple heuristic fallback: grab first meaningful line without digits
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if lines:
            for line in lines:
                if len(line) > 3 and not re.search(r'\d', line):
                    lower_line = line.lower()
                    # Skip common non-name headers/footers
                    if any(bad in lower_line for bad in ['invoice', 'tax', 'cash', 'credit', 'amount', 'rupees', 'only', 'buyer']):
                        continue
                    data['Name'] = line
                    break

    # Function to find money values next to a keyword
    def extract_money(keyword, text_lines):
        for img_line in text_lines:
            if re.search(keyword, img_line, re.IGNORECASE):
                # Search for digits with optional decimals
                money_match = re.findall(r'\b(\d+[\.,]\d{2})\b', img_line)
                if money_match:
                    # Take the last matched amount on that line as it's usually at the end
                    return money_match[-1].replace(',', '.')
        return '0.00'

    data['CGST_9'] = extract_money(r'\bcgst\b', lines)
    data['SGST_9'] = extract_money(r'\bsgst\b', lines)
    data['Amount'] = extract_money(r'(?i)\b(?:subtotal|sub-total|amount)\b(?!\s*(?:due|tax))', lines)
    data['Total_Amount'] = extract_money(r'(?i)\btotal\b(\s*amount|due|payable)?(?!\s*tax)', lines)
    
    return data
