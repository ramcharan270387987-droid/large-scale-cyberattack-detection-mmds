"""XLSX import contract and parity with the existing manual inference path."""
import io, unittest, json
from pathlib import Path
from openpyxl import Workbook
from src.interactive import inputs,evidence,portable
ROOT=Path(__file__).resolve().parents[1]

class ExcelAutofillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entry=next(e for e in evidence.models() if e['kind']=='LR')
        cls.model=portable.verify(ROOT/cls.entry['artifact'],cls.entry['sha256']);cls.features=cls.model['features']
    def workbook(self,headers=None,rows=None):
        b=Workbook();s=b.active;s.title='Features';s.append(self.features if headers is None else headers)
        for row in ([[0.]*18] if rows is None else rows):s.append(row)
        out=io.BytesIO();b.save(out);return out.getvalue()
    def test_examples_match_manual_predictions(self):
        examples=json.loads((ROOT/'dashboard/data/excel_demo_results.json').read_text())
        for example in examples:
            rows=inputs.parse_excel((ROOT/'dashboard/data'/example['filename']).read_bytes(),self.features)
            values=rows[0]['values'];expected=example['values']
            self.assertEqual(list(values),self.features)
            for name,value in values.items():
                self.assertGreater(value,0)
                self.assertAlmostEqual(value,expected[name],delta=max(1e-9,abs(value)*1e-12))
            seconds=values['flow_duration']/1e6
            self.assertAlmostEqual(values['flow_pkts_s'],(values['tot_fwd_pkts']+values['tot_bwd_pkts'])/seconds)
            self.assertAlmostEqual(values['flow_byts_s'],(values['totlen_fwd_pkts']+values['totlen_bwd_pkts'])/seconds)
            self.assertAlmostEqual(values['down_up_ratio'],values['tot_bwd_pkts']/values['tot_fwd_pkts'])
            self.assertAlmostEqual(portable.predict(self.model,values)['probability'],portable.predict(self.model,expected)['probability'])
    def test_selected_rows_and_blanks_preserved(self):
        data=self.workbook(rows=[[None]+[0.]*17,[10.]*18]);rows=inputs.parse_excel(data,self.features)
        self.assertIsNone(rows[0]['values'][self.features[0]]);self.assertEqual(rows[1]['row_number'],2)
        self.assertEqual(rows[1]['values'][self.features[0]],10.)
    def test_invalid_rows_and_formulas_are_not_scored(self):
        for bad in ['=1+2','text',-1,1e13]:
            rows=inputs.parse_excel(self.workbook(rows=[[bad]+[0.]*17,[1.]*18]),self.features)
            self.assertEqual([r['status'] for r in rows],['invalid','valid'])
    def test_schema_rejected(self):
        for header in [list(reversed(self.features)),self.features[:-1],self.features+['extra'],self.features[:-1]+[self.features[0]]]:
            with self.assertRaises(ValueError):inputs.parse_excel(self.workbook(header),self.features)
    def test_row_and_upload_limits(self):
        with self.assertRaises(ValueError):inputs.parse_excel(b'x'*(inputs.MAX_BYTES+1),self.features)
        with self.assertRaises(ValueError):inputs.parse_excel(self.workbook(rows=[[0.]*18]*501),self.features)
    def test_empty_or_corrupt_workbook(self):
        for data in [b'',b'not an excel file',self.workbook(rows=[])]:
            with self.assertRaises(ValueError):inputs.parse_excel(data,self.features)

if __name__=='__main__':unittest.main()
