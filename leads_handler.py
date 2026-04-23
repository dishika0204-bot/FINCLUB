import os
import openpyxl
from datetime import datetime

LEADS_FILE = "leads.xlsx"

def append_lead(name, email, service, inquiry):
    if not os.path.exists(LEADS_FILE):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Leads"
        ws.append(["Timestamp", "Name", "Email", "Service", "Inquiry"])
    else:
        wb = openpyxl.load_workbook(LEADS_FILE)
        ws = wb.active

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ws.append([timestamp, name, email, service, inquiry])
    
    try:
        wb.save(LEADS_FILE)
    except PermissionError:
        raise PermissionError(f"Cannot save to {LEADS_FILE}. Please close the Excel file if it is currently open.")
