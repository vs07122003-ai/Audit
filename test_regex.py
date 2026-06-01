from app.parser import parse_billing_data
import json

sample_text = """
ACME Corp Ltd.
123 Business Road
Invoice No: INV-2023-001
Date: 15-08-2023
GSTIN: 22AAAAA0000A1Z5

Item 1 - Widget A    $50.00
Item 2 - Widget B    $50.00

Subtotal      100.00
CGST @ 9%     9.00
SGST @ 9%     9.00
Total Amount  118.00
"""

print("Running Regex Parser Test...")
parsed = parse_billing_data(sample_text)
print(json.dumps(parsed, indent=4))

# Assertions
assert parsed['Name'] == 'ACME Corp Ltd.', f"Failed Name: {parsed['Name']}"
assert parsed['Invoice_Number'] == 'INV-2023-001', f"Failed Invoice: {parsed['Invoice_Number']}"
assert parsed['Date'] == '15-08-2023', f"Failed Date: {parsed['Date']}"
assert parsed['GST_Number'] == '22AAAAA0000A1Z5', f"Failed GST: {parsed['GST_Number']}"
assert parsed['Amount'] == '100.00', f"Failed Amount: {parsed['Amount']}"
assert parsed['CGST_9'] == '9.00', f"Failed CGST: {parsed['CGST_9']}"
assert parsed['SGST_9'] == '9.00', f"Failed SGST: {parsed['SGST_9']}"
assert parsed['Total_Amount'] == '118.00', f"Failed Total: {parsed['Total_Amount']}"

print("All tests passed successfully!")
