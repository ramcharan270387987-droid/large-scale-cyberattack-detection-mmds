"""Build two complete synthetic feature examples; never labelled ground truth."""
from pathlib import Path
import json,statistics
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from src.interactive import evidence,portable,inputs
ROOT=Path(__file__).resolve().parents[1]

def example(features,duration,fwd,bwd,fwd_size,bwd_size,forward_span,backward_span,iat_std,syn,ack,rst,fin):
    lengths=[fwd_size]*fwd+[bwd_size]*bwd
    values=dict(zip(features,[duration,fwd,bwd,fwd*fwd_size,bwd*bwd_size,statistics.mean(lengths),statistics.stdev(lengths),duration/(fwd+bwd-1),iat_std,forward_span/(fwd-1),backward_span/(bwd-1),(fwd+bwd)/(duration/1e6),sum(lengths)/(duration/1e6),bwd/fwd,syn,ack,rst,fin]))
    return values

def main():
    models=[portable.verify(ROOT/e['artifact'],e['sha256']) for e in evidence.models()];features=models[0]['features']
    scenarios=[('mmds_duration_count.xlsx','Bidirectional exchange',example(features,2000000,24,20,600,1000,1800000,1800000,12000,2,42,1,2)),('mmds_higher_counts.xlsx','Short high-packet-rate burst',example(features,500000,900,100,60,120,450000,400000,200,850,100,30,2))]
    receipt=[]
    for filename,title,values in scenarios:
        book=Workbook();sheet=book.active;sheet.title='Features';sheet.append(features);sheet.append([values[n] for n in features]);sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions
        for c in sheet[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='243B58');c.alignment=Alignment(wrap_text=True)
        sheet.row_dimensions[1].height=36
        for col in sheet.columns:sheet.column_dimensions[col[0].column_letter].width=24
        for c in sheet[2]:c.number_format='0.000000'
        results=[]
        for model in models:
            r=portable.predict(model,values);results.append({k:r[k] for k in ['model','label','threshold']+(['probability'] if 'probability' in r else ['squared_distance'])})
        info=book.create_sheet('Instructions')
        lines=[title,'Synthetic numerical demonstration; not a captured flow or verified benign/attack label.','All 18 features are populated with non-zero values. No training medians are needed.','Duration and IAT values use microseconds in these examples. Rates use seconds.','Packet lengths are derived from the synthetic forward/backward packet lengths; sample standard deviation is used.','Directional timing spans are illustrative; extractor-specific definitions may differ.','TCP flag counts may overlap because one packet can carry several flags.','Upload under Interactive inference → Excel autofill, select row 1, then Run inference.','Keep feature headers and their order. Edit values if needed. Maximum 500 rows and 1 MiB.','Actual current model outputs follow. These do not establish ground truth:']
        for line in lines:info.append([line])
        for result in results:info.append([json.dumps(result)])
        info.column_dimensions['A'].width=120
        for row in info:
            row[0].alignment=Alignment(wrap_text=True,vertical='top');info.row_dimensions[row[0].row].height=32
        path=ROOT/'dashboard/data'/filename;book.save(path)
        parsed=inputs.parse_excel(path.read_bytes(),features)[0]['values']
        assert all(v>0 for v in parsed.values())
        receipt.append({'filename':filename,'scenario':title,'synthetic':True,'ground_truth':None,'values':values,'predictions':results})
    (ROOT/'dashboard/data/excel_demo_results.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
