#!/usr/bin/env python3
"""Propagate the reported calibration component only; no raw-signal correction.

The interval calculation is conditional on the source sensitivity interval. It is
not a full instrument uncertainty budget or a deterministic diagnosis guarantee.
"""
from pathlib import Path
from fractions import Fraction
from decimal import Decimal, localcontext
import csv, hashlib, json

ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def decimal(x):
    with localcontext() as ctx:
        ctx.prec=32
        return format(Decimal(x.numerator)/Decimal(x.denominator),'f')
def write_csv(path, rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

lock=json.loads((ROOT/'DESIGN_LOCK.json').read_text())
source=ROOT/'saarland_r2/calibration_points.csv'
rows=list(csv.DictReader(source.open()))
out=[];holds=[]
bands=[(1,20,Fraction('0.021')),(20,100,Fraction('0.019')),(100,2500,Fraction('0.015')),(2500,10000,Fraction('0.028'))]
for row in rows:
    f=int(row['frequency_hz'])
    candidates=[(lo,hi,u) for lo,hi,u in bands if lo<f<hi]
    for axis in 'XYZ':
        value=row[f'{axis}_mV_per_g']
        if not value:continue
        s=Fraction(value)
        if len(candidates)!=1:
            holds.append({'axis':axis,'frequency_hz':f,'sensitivity_mV_per_g':value,'reason':'Printed frequency-band boundary; uncertainty assignment not inferred'})
            continue
        lo,hi,u=candidates[0]
        assert 0<u<1 and s>0
        U=s*u;std=U/Fraction(lock['coverage_factor']);a=s-U;b=s+U
        invlo=1/(1+u);invhi=1/(1-u)
        assert a>0 and s/b==invlo and s/a==invhi
        out.append({'axis':axis,'frequency_hz':f,'source_band_hz':f'{lo}-{hi}',
                    'sensitivity_mV_per_g':value,'relative_expanded_percent':decimal(u*100),
                    'coverage_factor':lock['coverage_factor'],'source_stated_confidence_percent':lock['certificate_stated_confidence_percent'],
                    'expanded_contribution_mV_per_g':decimal(U),'standard_contribution_mV_per_g':decimal(std),
                    'sensitivity_lower_mV_per_g':decimal(a),'sensitivity_upper_mV_per_g':decimal(b),
                    'conditional_inverse_factor_lower_exact':str(invlo),'conditional_inverse_factor_upper_exact':str(invhi),
                    'conditional_inverse_factor_lower':decimal(invlo),'conditional_inverse_factor_upper':decimal(invhi),
                    'conditional_common_RMS_distance_factor_lower_exact':str(invlo**2),'conditional_common_RMS_distance_factor_upper_exact':str(invhi**2),
                    'conditional_common_RMS_distance_factor_lower':decimal(invlo**2),'conditional_common_RMS_distance_factor_upper':decimal(invhi**2),
                    'scope':'Calibration contribution at this tabulated frequency only; not applied to broadband records'})
assert len(out)==24 and len(holds)==6
assert {x['frequency_hz'] for x in holds}=={20,100}
assert len({(x['axis'],x['frequency_hz']) for x in out+holds})==30
write_csv(ROOT/'CALIBRATION_COMPONENTS.csv',out)
write_csv(ROOT/'CALIBRATION_BOUNDARY_HOLDS.csv',holds)
qa={'source_csv_sha256':sha(source),'design_lock_sha256':sha(ROOT/'DESIGN_LOCK.json'),
    'script_sha256':sha(Path(__file__)),'source_certificate_sha256':lock['source_certificate_sha256'],
    'source_points':30,'propagated_calibration_points':24,'boundary_holds':6,
    'exact_rational_interval_endpoints':True,'arithmetic_assertions':'PASS',
    'component_admission':'KEEP_CALIBRATION_PARAMETER_COMPONENT_ONLY',
    'complete_in_use_physical_error_set':'HOLD','csv_voltage_or_acceleration_conversion':'NOT_PERFORMED',
    'raw_signal_access_or_rerun':'NONE','diagnostic_outputs_changed':0,
    'confidence_scope':'Certificate statement for calibrated parameters only; no simultaneous coverage or hard bound inferred'}
(ROOT/'CALIBRATION_COMPONENT_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
print(json.dumps(qa,indent=2))

