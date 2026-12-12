from pathlib import Path
import json,base64
p=Path(__file__).resolve().parent
old=p.parent.parent/'research'/'mz137-reproducibility'/'practitioner'
d=json.loads((p/'constructed.json').read_text())
s=(p/'ui.html').read_text()
wb={n:base64.b64encode((p/n).read_bytes()).decode() for n in ('H5_R3_Example.xlsx','H5_R3_Blank_Template.xlsx')}
profile={'schema':'H5_RAW_CSV_PROFILE_1','feature_definition':'centered_sample_index_AR5_nearest_even_1e-6','channels':d['channels'],'scales':d['scales'],'threshold':d['threshold'],'expected':3,'span':[1,2],'context':'Illustrative profile only; replace with justified settings','model_source':'Constructed placeholder; not a calibrated model'}
for k,v in {'__CORE__':'core.js','__RAW__':'raw.js','__SHA__':'sha256.js','__XLSX__':'xlsx_intake.js'}.items():s=s.replace(k,(old/v).read_text())
for k,v in {'__EXT__':'extensions.js','__UIJS__':'ui.js'}.items():s=s.replace(k,(p/v).read_text())
for k,v in {'__DATA__':{'demo':d},'__WORKBOOKS__':wb,'__PROFILE__':profile,'__NEW_UNITS__':[]}.items():s=s.replace(k,json.dumps(v,ensure_ascii=True,separators=(',',':')).replace('</','<\\/'))
s=s.replace('__MEASURED_OPTIONS__','').replace('__MEASURED_BUTTON__','').replace('__RIGHTS__','<p class="small">The bundled example is constructed; no third-party measured arrays or private author materials are included. External research sources retain their own terms.</p>')
(p/'index.html').write_text(s)
