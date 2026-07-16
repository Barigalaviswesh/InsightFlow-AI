import io
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

def export_dataset_to_excel(df: pd.DataFrame, summary_stats: dict) -> io.BytesIO:
    wb = Workbook()
    
    # Sheet 1: Raw/Clean Data
    ws1 = wb.active
    ws1.title = "Dataset Cleaned"
    
    # Fills & Fonts
    header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    data_font = Font(name="Calibri", size=11, bold=False)
    
    # Write dataframe to ws1
    for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
        for c_idx, value in enumerate(row, 1):
            cell = ws1.cell(row=r_idx, column=c_idx, value=value)
            if r_idx == 1:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.font = data_font
                
    # Auto-adjust column width
    for col in ws1.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = col[0].column_letter
        ws1.column_dimensions[col_letter].width = max(max_len + 3, 10)
        
    # Sheet 2: Summary Metrics
    ws2 = wb.create_sheet(title="Analysis Summary")
    
    ws2.cell(row=1, column=1, value="Column Name").font = header_font
    ws2.cell(row=1, column=1).fill = header_fill
    ws2.cell(row=1, column=2, value="Metric").font = header_font
    ws2.cell(row=1, column=2).fill = header_fill
    ws2.cell(row=1, column=3, value="Value").font = header_font
    ws2.cell(row=1, column=3).fill = header_fill
    
    row_num = 2
    for col_name, stats in summary_stats.items():
        for stat_name, stat_val in stats.items():
            ws2.cell(row=row_num, column=1, value=col_name).font = data_font
            ws2.cell(row=row_num, column=2, value=stat_name).font = data_font
            ws2.cell(row=row_num, column=3, value=stat_val).font = data_font
            row_num += 1
            
    # Auto-adjust column width ws2
    for col in ws2.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = col[0].column_letter
        ws2.column_dimensions[col_letter].width = max(max_len + 3, 12)
        
    # Save workbook to memory stream
    excel_stream = io.BytesIO()
    wb.save(excel_stream)
    excel_stream.seek(0)
    
    return excel_stream
