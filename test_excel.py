from app.exporter import export_to_excel
import os

dummy_data = [
    {
        'Date': '12/1/2026',
        'Name': 'HINDUSTAN ENTERPRISES',
        'GST_Number': '29AFHPP0687G1Z2',
        'Invoice_Number': 'HS15039',
        'Amount': '694.88',
        'CGST_9': '62.54',
        'SGST_9': '62.54',
        'Total_Amount': '819.96'
    },
    {
        'Date': '16-01-2026',
        'Name': 'HINDUSTAN ENTERPRISES',
        'GST_Number': '29AFHPP0687G1Z2',
        'Invoice_Number': 'HS15240',
        'Amount': '1093.18',
        'CGST_9': '98.39',
        'SGST_9': '98.39',
        'Total_Amount': '1289.95'
    }
]

output_dir = os.path.dirname(os.path.abspath(__name__))
export_to_excel(dummy_data, output_dir, 'test_formatted.xlsx')
print("Saved test_formatted.xlsx")
