import os
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

from openpyxl.utils import get_column_letter

def export_to_excel(data_list, output_dir, filename="input.xlsx"):
    output_path = os.path.join(output_dir, filename)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "INPUT BILL"
    
    if not data_list:
        wb.save(output_path)
        return output_path
        
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )
    
    # Split data list into CGST/SGST and IGST
    cgst_sgst_list = []
    igst_list = []
    for item in data_list:
        try:
            igst_val = float(item.get('IGST_18', 0))
        except:
            igst_val = 0.0
        if igst_val > 0 or item.get('Bill_Type') == 'igst':
            igst_list.append(item)
        else:
            cgst_sgst_list.append(item)

    # Unified 9-column layout to prevent column shifting/collisions
    headers = ["Dated", "Name", "GSTIN", "BILL NO.", "AMOUNT", "9%", "9%", "18%", "Toatal"]
    
    current_row = 1
    label_col = 4
    val_col = 5

    # Table 1: CGST/SGST (only print if there are entries or if the overall list has no IGST)
    if cgst_sgst_list or not igst_list:
        # Title Row
        ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=len(headers))
        title_cell = ws.cell(row=current_row, column=1)
        title_cell.value = "INPUT BILL"
        title_cell.font = Font(bold=True, color="FF0000")
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        for col in range(1, len(headers) + 1):
            ws.cell(row=current_row, column=col).border = thin_border
            
        current_row += 1
        
        # Header Row
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=current_row, column=col)
            cell.value = h
            cell.font = Font(bold=True, color="D2691E")
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = thin_border
            
        current_row += 1
        sum_amount, sum_cgst, sum_sgst, sum_total = 0.0, 0.0, 0.0, 0.0
        
        for item in cgst_sgst_list:
            try: amt = float(item.get('Amount', '0'))
            except: amt = 0.0
            try: cgst = float(item.get('CGST_9', '0'))
            except: cgst = 0.0
            try: sgst = float(item.get('SGST_9', '0'))
            except: sgst = 0.0
            try: tot = float(item.get('Total_Amount', '0'))
            except: tot = 0.0
                
            sum_amount += amt
            sum_cgst += cgst
            sum_sgst += sgst
            sum_total += tot
            
            row_data = [
                item.get('Date', ''),
                item.get('Name', ''),
                item.get('GST_Number', ''),
                item.get('Invoice_Number', ''),
                amt,
                cgst,
                sgst,
                "",  # IGST column remains empty in CGST/SGST table
                tot
            ]
            
            for col, val in enumerate(row_data, 1):
                cell = ws.cell(row=current_row, column=col)
                cell.value = val
                cell.border = thin_border
                cell.alignment = Alignment(horizontal='center', vertical='center')
                
            current_row += 1
            
        summary_row = current_row + 1
        summaries_cgst_sgst = [
            ("Tatal", sum_amount),
            ("9% SGST", sum_sgst),
            ("9% CGST", sum_cgst),
            ("Grand total", sum_total)
        ]
        
        for i, (label, val) in enumerate(summaries_cgst_sgst):
            r = summary_row + i
            c_label = ws.cell(row=r, column=label_col)
            c_val = ws.cell(row=r, column=val_col)
            
            c_label.value = label
            c_label.border = thin_border
            c_label.alignment = Alignment(horizontal='center', vertical='center')
            
            c_val.value = val
            c_val.border = thin_border
            c_val.alignment = Alignment(horizontal='center', vertical='center')
            
        current_row = summary_row + len(summaries_cgst_sgst)

    # Table 2: IGST (only print if there are actual IGST entries)
    if igst_list:
        if cgst_sgst_list:
            # Separation gap of 4 rows
            current_row += 4
        else:
            # Title Row if no CGST/SGST list exists
            ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=len(headers))
            title_cell = ws.cell(row=current_row, column=1)
            title_cell.value = "INPUT BILL"
            title_cell.font = Font(bold=True, color="FF0000")
            title_cell.alignment = Alignment(horizontal='center', vertical='center')
            for col in range(1, len(headers) + 1):
                ws.cell(row=current_row, column=col).border = thin_border
            current_row += 1

        # Header Row
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=current_row, column=col)
            cell.value = h
            cell.font = Font(bold=True, color="D2691E")
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = thin_border
            
        current_row += 1
        sum_amount_igst, sum_igst, sum_total_igst = 0.0, 0.0, 0.0
        
        for item in igst_list:
            try: amt = float(item.get('Amount', '0'))
            except: amt = 0.0
            try: igst = float(item.get('IGST_18', '0'))
            except: igst = 0.0
            try: tot = float(item.get('Total_Amount', '0'))
            except: tot = 0.0
                
            sum_amount_igst += amt
            sum_igst += igst
            sum_total_igst += tot
            
            row_data = [
                item.get('Date', ''),
                item.get('Name', ''),
                item.get('GST_Number', ''),
                item.get('Invoice_Number', ''),
                amt,
                "",  # CGST 9% column empty
                "",  # SGST 9% column empty
                igst,
                tot
            ]
            
            for col, val in enumerate(row_data, 1):
                cell = ws.cell(row=current_row, column=col)
                cell.value = val
                cell.border = thin_border
                cell.alignment = Alignment(horizontal='center', vertical='center')
                
            current_row += 1
            
        summary_row_igst = current_row + 1
        summaries_igst = [
            ("Tatal", sum_amount_igst),
            ("18% IGST", sum_igst),
            ("Grand total", sum_total_igst)
        ]
        
        for i, (label, val) in enumerate(summaries_igst):
            r = summary_row_igst + i
            c_label = ws.cell(row=r, column=label_col)
            c_val = ws.cell(row=r, column=val_col)
            
            c_label.value = label
            c_label.border = thin_border
            c_label.alignment = Alignment(horizontal='center', vertical='center')
            
            c_val.value = val
            c_val.border = thin_border
            c_val.alignment = Alignment(horizontal='center', vertical='center')
            
        current_row = summary_row_igst + len(summaries_igst)

    # Auto-adjust column widths based on content
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            # Skip title row and very long strings to keep width reasonable
            if cell.row == 1 or (cell.value and len(str(cell.value)) > 40):
                continue
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    wb.save(output_path)
    return output_path

def export_output_to_excel(data_list, output_dir, filename="output.xlsx"):
    output_path = os.path.join(output_dir, filename)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "OUTPUT BILL"
    
    if not data_list:
        wb.save(output_path)
        return output_path
        
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )
    
    # Check if IGST exists anywhere in the data
    show_igst = False
    for item in data_list:
        try:
            if not item.get('Is_Cancelled'):
                if float(item.get('IGST_18', 0)) > 0:
                    show_igst = True
                    break
        except: pass

    headers = ["NAME", "GST NO.", "BILL NO.", "DATE", "AMOUNT", "CGST 9%", "SGST 9%"]
    if show_igst:
        headers.append("IGST 18%")
    headers.append("Total")

    current_row = 1
    # Header Row
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=current_row, column=col)
        cell.value = h
        cell.font = Font(bold=True)
        cell.border = thin_border
        cell.alignment = Alignment(horizontal='center', vertical='center')
        
    current_row += 1
    sum_amount, sum_cgst, sum_sgst, sum_igst, sum_total = 0.0, 0.0, 0.0, 0.0, 0.0
    
    for item in data_list:
        if item.get('Is_Cancelled'):
            row_data = [
                item.get('Name', ''),
                item.get('GST_Number', ''),
                item.get('Invoice_Number', ''),
                item.get('Date', '')
            ]
            for col, val in enumerate(row_data, 1):
                cell = ws.cell(row=current_row, column=col)
                cell.value = val
                cell.border = thin_border
                cell.alignment = Alignment(horizontal='center', vertical='center')
                
            ws.merge_cells(start_row=current_row, start_column=5, end_row=current_row, end_column=len(headers))
            c_cell = ws.cell(row=current_row, column=5)
            c_cell.value = "Cancelled"
            c_cell.alignment = Alignment(horizontal='center', vertical='center')
            for col in range(5, len(headers) + 1):
                ws.cell(row=current_row, column=col).border = thin_border
        else:
            try: amt = float(item.get('Amount', '0'))
            except: amt = 0.0
            try: cgst = float(item.get('CGST_9', '0'))
            except: cgst = 0.0
            try: sgst = float(item.get('SGST_9', '0'))
            except: sgst = 0.0
            try: igst = float(item.get('IGST_18', '0'))
            except: igst = 0.0
            try: tot = float(item.get('Total_Amount', '0'))
            except: tot = 0.0
            
            sum_amount += amt
            sum_cgst += cgst
            sum_sgst += sgst
            sum_igst += igst
            sum_total += tot
            
            row_data = [
                item.get('Name', ''),
                item.get('GST_Number', ''),
                item.get('Invoice_Number', ''),
                item.get('Date', ''),
                amt, cgst, sgst
            ]
            if show_igst:
                row_data.append(igst)
            row_data.append(tot)
            
            for col, val in enumerate(row_data, 1):
                cell = ws.cell(row=current_row, column=col)
                cell.value = val
                cell.border = thin_border
                cell.alignment = Alignment(horizontal='center', vertical='center')
        current_row += 1
        
    summary_row = current_row + 1
    summaries = [
        ("Total", sum_amount),
        ("9% CGST", sum_cgst),
        ("9% SGST", sum_sgst)
    ]
    if show_igst:
        summaries.append(("18% IGST", sum_igst))
    summaries.append(("GRAND TOTAL", sum_total))
    
    for i, (label, val) in enumerate(summaries):
        r = summary_row + i
        c_label = ws.cell(row=r, column=4)
        c_val = ws.cell(row=r, column=5)
        
        c_label.value = label
        c_label.border = thin_border
        c_label.alignment = Alignment(horizontal='center', vertical='center')
        
        c_val.value = val
        c_val.border = thin_border
        c_val.alignment = Alignment(horizontal='center', vertical='center')
        
    wb.save(output_path)
    return output_path

    wb.save(output_path)
    return output_path

def export_to_pdf(data_dict, output_dir, filename="invoice_report.pdf"):
    """
    Creates a nicely formatted PDF report for a single invoice's extracted data.
    """
    output_path = os.path.join(output_dir, filename)
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "Extracted Invoice Data Report")
    
    c.setFont("Helvetica", 12)
    y_position = height - 100
    
    for key, value in data_dict.items():
        if key == 'Original_File':
            continue
        c.drawString(50, y_position, f"{key.replace('_', ' ')}: {value}")
        y_position -= 30
        
    c.save()
    return output_path
