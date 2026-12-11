#!/usr/bin/env python3
import json, re
from datetime import date, datetime, timedelta
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'input'
OUTPUT = ROOT / 'data' / 'escalations.json'
REQUIRED = ['Country','Case Type','Ticket / SO #','Date Opened','Customer Name','Product / Platform','Category','Status (raw)','Severity (normalized)','Issue / History','Follow-up Owner','Last Update Date']
DATE_FIELDS = ['Date Opened','Last Update Date','Closed Date','PRESTO Creation Date','Next Action Due Date','Reporting Week']
IGNORE_SHEETS = {'instructions','instruction','read me','readme','summary','dashboard','lookup','lists','config'}
COUNTRY_ALIASES = {'MALAYSIA':'MY','SINGAPORE':'SG','THAILAND':'TH','VIETNAM':'VN','PHILIPPINES':'PH','INDONESIA':'ID','PAKISTAN':'PK','BANGLADESH':'BD','BRUNEI':'BN','SRI LANKA':'LK','AUSTRALIA':'AU','NEW ZEALAND':'NZ'}

def clean(v):
    if v is None: return ''
    if isinstance(v, (datetime, date)): return v.isoformat()[:10]
    return str(v).strip()

def excel_date(v):
    if isinstance(v, (datetime, date)): return v.isoformat()[:10]
    if isinstance(v, (int, float)) and 20000 < v < 80000:
        return (datetime(1899,12,30) + timedelta(days=float(v))).date().isoformat()
    return clean(v)

def number(v):
    if v in (None, ''): return 0
    try: return float(re.sub(r'[^0-9.-]','',str(v)))
    except: return 0

def sheet_country(title):
    t = re.sub(r'[_-]+',' ',title).strip().upper()
    if t in COUNTRY_ALIASES: return COUNTRY_ALIASES[t]
    m = re.match(r'^([A-Z]{2})(?:\s|$)',t)
    return m.group(1) if m else ''

def find_header(ws, max_scan=20):
    for row_no, row in enumerate(ws.iter_rows(min_row=1, max_row=min(ws.max_row,max_scan), values_only=True),1):
        vals=[clean(x) for x in row]
        if 'Ticket / SO #' in vals and ('Country' in vals or 'Case Type' in vals):
            return row_no, vals
    return None, None

def main():
    records, warnings, sheet_stats = {}, [], []
    files = sorted([*INPUT.glob('*.xlsx'), *INPUT.glob('*.xlsm')])
    if not files: raise SystemExit('No .xlsx or .xlsm files found in input/')
    for path in files:
        wb = load_workbook(path, data_only=True, read_only=True)
        usable = 0
        for ws in wb.worksheets:
            if ws.title.strip().lower() in IGNORE_SHEETS: continue
            header_row, headers = find_header(ws)
            if not headers: continue
            ix = {h:i for i,h in enumerate(headers) if h}
            missing = [h for h in REQUIRED if h not in ix and h != 'Country']
            inferred_country = sheet_country(ws.title)
            if 'Country' not in ix and not inferred_country:
                warnings.append(f'{path.name} / {ws.title}: Country column missing and country cannot be inferred from sheet name')
                continue
            if missing:
                warnings.append(f"{path.name} / {ws.title}: missing columns: {', '.join(missing)}")
                continue
            usable += 1; accepted = 0
            for row_no, row in enumerate(ws.iter_rows(min_row=header_row+1, values_only=True), header_row+1):
                obj = {h: (row[i] if i < len(row) else '') for h,i in ix.items()}
                raw_country = clean(obj.get('Country')).upper()
                ticket = clean(obj.get('Ticket / SO #'))
                substantive = any(clean(obj.get(h)) for h in ['Case Type','Ticket / SO #','Customer Name','Status (raw)','Issue / History','Follow-up Owner'])
                if not substantive: continue
                country = raw_country or inferred_country
                if not country or not ticket:
                    warnings.append(f'{path.name} / {ws.title} row {row_no}: missing Country or Ticket / SO #')
                    continue
                for h in DATE_FIELDS: obj[h] = excel_date(obj.get(h))
                for h in headers:
                    if h and h not in DATE_FIELDS: obj[h] = clean(obj.get(h))
                obj['Country'] = country
                obj['Revenue-at-risk (optional)'] = number(obj.get('Revenue-at-risk (optional)'))
                obj['_source'] = path.name
                obj['_sheet'] = ws.title
                obj['_row'] = row_no
                key = f'{country}|{ticket}'
                old = records.get(key)
                def stamp(x): return x.get('Reporting Week') or x.get('Last Update Date') or x.get('Date Opened') or ''
                if old is None or stamp(obj) >= stamp(old): records[key] = obj
                accepted += 1
            sheet_stats.append({'file':path.name,'sheet':ws.title,'country':inferred_country,'rowsProcessed':accepted})
        if not usable: warnings.append(f'{path.name}: no valid country data worksheets found')
    payload={'generatedAt':datetime.now().astimezone().isoformat(timespec='seconds'),'sourceFiles':[p.name for p in files],'worksheets':sheet_stats,'recordCount':len(records),'warnings':warnings,'records':list(records.values())}
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    OUTPUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Built {len(records)} records from {len(files)} workbook(s), {len(sheet_stats)} worksheet(s); {len(warnings)} warning(s)')

if __name__ == '__main__': main()
