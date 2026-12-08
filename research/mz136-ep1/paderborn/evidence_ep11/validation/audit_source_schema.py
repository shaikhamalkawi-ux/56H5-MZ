#!/usr/bin/env python3
"""Read-only source-schema audit; no features, fitting or decision selection."""
from pathlib import Path
import csv,json
import numpy as np
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parent
cfg=json.loads((ROOT/'ANALYSIS_LOCK.json').read_text())
manifest=json.loads((ROOT/'RAW_ACQUISITION_MANIFEST.json').read_text())
assert manifest['status']=='PASS'
selected=cfg['representation']['channels'];rows=[]
for rec in manifest['members']:
 p=ROOT/rec['saved_path'];root=loadmat(p,simplify_cells=True)[p.stem]
 channels={r['Name']:r for r in root['Y']};axes=root['X']
 indexes=[int(channels[c]['XIndex']) for c in selected]
 assert len(set(indexes))==1
 axis=axes[indexes[0]-1];t=np.asarray(axis['Data'],dtype=float).reshape(-1)
 dt=np.diff(t);assert np.isfinite(t).all() and (dt>0).all()
 ns=[len(np.asarray(channels[c]['Data']).reshape(-1)) for c in selected]
 assert ns==[len(t)]*3
 native_units=[np.asarray(channels[c]['Unit']).size==0 for c in selected]
 rows.append({'file':p.name,'samples':len(t),'shared_XIndex':indexes[0],
              'raster':str(axis['Raster']),'first_time':float(t[0]),
              'last_time':float(t[-1]),'time_span':float(t[-1]-t[0]),
              'min_time_step':float(dt.min()),'max_time_step':float(dt.max()),
              'max_absolute_nominal_time_step_error':float(np.max(np.abs(dt-1/64000))),
              'all_selected_native_unit_fields_empty':all(native_units)})
out=ROOT/'results'
with (out/'SOURCE_SCHEMA.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary={'files_checked':len(rows),'sample_counts':sorted({r['samples'] for r in rows}),
         'shared_axis_indexes':sorted({r['shared_XIndex'] for r in rows}),
         'source_time_spans':sorted({r['time_span'] for r in rows}),
         'max_absolute_nominal_time_step_error':max(r['max_absolute_nominal_time_step_error'] for r in rows),
         'files_with_all_selected_unit_fields_empty':sum(r['all_selected_native_unit_fields_empty'] for r in rows),
         'source_time_coordinates_inspected':True,'calibrated_clock_accuracy_inferred':False,
         'interpretation':'Native schema/time-coordinate check only; it does not supply physical conversion or in-use calibration.'}
(out/'SOURCE_SCHEMA_AUDIT.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
