"""Re-render the frozen UPC figure, removing only two redundant figure-text lines.

Usage from the directory containing figures/inputs:
    python redraw_upc_conflict.py --input-dir figures/inputs --output-dir figures

Only the UPC artwork section of the frozen EP9 plotting script is used. The
1,600-cell grid is read from its preserved EP8 result CSV, not recomputed from
exemplar assignments. The eight compact labels use the original display-only
ratio transformation. No fitting, feasibility search or new scientific result
is performed. The original tight export box is retained, so canvas, axes, data
geometry and printed size are unchanged. Outputs include a reconstruction of
the original, the cleaned PDF, matched-width previews and a two-page QA atlas.
"""
from pathlib import Path
import argparse, csv, hashlib, json
from fractions import Fraction
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.backends.backend_pdf import FigureCanvasPdf
from matplotlib.backend_bases import _get_renderer
import fitz

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--input-dir',type=Path,default=Path('figures/inputs'))
parser.add_argument('--output-dir',type=Path,default=Path('figures'))
args=parser.parse_args()
I=args.input_dir; O=args.output_dir; O.mkdir(parents=True,exist_ok=True)

# Locked identities from the verified EP8 package and the EP9 public release.
EXPECTED={
 'upc_grid_exact.csv':'6983471f842fe45857e2d264f68f27edfd8f3cd53de1b02162da763510ab2b59',
 'compact_upc_conflict.csv':'974d904b695947b994a72cc1e93300ca4c6159b369076d17b99fd0b63c38035a',
 'upc_two_targets.csv':'e67deeb06cd0b6d6a67bea66732a1ab31f0a7f3c125e3398f4bd4b8f308412eb',
}
for name,digest in EXPECTED.items():
 if hashlib.sha256((I/name).read_bytes()).hexdigest()!=digest:
  raise ValueError('Frozen input identity mismatch: '+name)

# The same plotting defaults as the original source.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42,'axes.labelsize':9,'axes.titlesize':10,'legend.fontsize':8,'hatch.linewidth':.35,'axes.titleweight':'bold'})
ink='#172d42';teal='#007f75';blue='#205b80';gold='#b35b21';gray='#526676';light='#eaf2f4'

# Load the preserved plotting grid. Parsing the stored rational is an identity
# check on its displayed float; the underlying assignment analysis is not run.
grid_rows=list(csv.DictReader((I/'upc_grid_exact.csv').open()))
assert len(grid_rows)==1600
G=np.empty((40,40));seen=set()
best=Fraction(118648728968511,119747212457750)  # Archived figure metadata.
maxcells=[]
for row in grid_rows:
 i=int(row['exemplar_19']);j=int(row['exemplar_28'])
 assert 0<=i<40 and 0<=j<40 and (i,j) not in seen
 seen.add((i,j));G[i,j]=float(row['display_ratio'])
 assert G[i,j]==float(Fraction(row['bottleneck_exact']))
 if row['bottleneck_exact']==str(best):maxcells.append((i,j))
assert len(seen)==1600 and maxcells

# Original compact-witness label formatting only. The eight archived joins and
# blockers are not searched or changed.
rows=list(csv.DictReader((I/'upc_two_targets.csv').open()));assert len(rows)==2
A,B=[np.asarray(json.loads(r['correct']),dtype=np.int64) for r in rows]
C=pd.read_csv(I/'compact_upc_conflict.csv');assert len(C)==8
compact=np.zeros((4,2));cs=[9,10,30,33];ct=[0,31];labels={}
for r in C.itertuples():
 p=json.loads(r.joined_radius);w=json.loads(r.wrong_distance);i=cs.index(r.true_template_a);j=ct.index(r.true_template_b);assert p==np.maximum(A[r.true_template_a],B[r.true_template_b]).tolist();g=max(Fraction(d,q) for d,q in zip(w,p));assert g<=1;compact[i,j]=float(g);labels[i,j]=f'S1:{r.wrong_template}\n{float(g):.3f}'

# BEGIN ORIGINAL UPC ARTWORK: unchanged layout, axes, data and labels.
fig=plt.figure(figsize=(6.75,4.35));gs=fig.add_gridspec(2,2,width_ratios=[1.35,.76],height_ratios=[1,.065],left=.1,right=.97,top=.82,bottom=.15,wspace=.36,hspace=.46);a=fig.add_subplot(gs[0,0]);b=fig.add_subplot(gs[0,1]);cax=fig.add_subplot(gs[1,:]);cmap=plt.get_cmap('viridis');norm=plt.Normalize(0,1)
# pcolormesh with rasterized=False generates native vector paths, including colorbar.
mesh=a.pcolormesh(np.arange(41)-.5,np.arange(41)-.5,G,cmap=cmap,norm=norm,rasterized=False,shading='flat');a.set_aspect('equal');a.invert_yaxis();a.set(xticks=[0,9,19,29,39],yticks=[0,9,19,29,39],xlabel='Exemplar for target 28',ylabel='Exemplar for target 19');a.set_title('(a) Full assignment grid',loc='left')
# Mark one attaining assignment, as in original, rather than covering ties.
i,j=maxcells[0];a.add_patch(Rectangle((j-.5,i-.5),1,1,fc='none',ec='white',lw=1.5));a.add_patch(Rectangle((j-.5,i-.5),1,1,fc='none',ec=ink,lw=.45))
b.pcolormesh(np.arange(3)-.5,np.arange(5)-.5,compact,cmap=cmap,norm=norm,rasterized=False,shading='flat',edgecolors='white',lw=.6);b.invert_yaxis();b.set(xticks=[0,1],xticklabels=ct,yticks=range(4),yticklabels=cs,xlabel='Target 28 exemplar',ylabel='Target 19 exemplar');b.set_title('(b) Minimal joins',loc='left');b.set_aspect('equal')
for (i,j),t in labels.items():b.text(j,i,t,ha='center',va='center',fontsize=8.3,color=ink)
cb=fig.colorbar(mesh,cax=cax,orientation='horizontal',ticks=[0,.25,.5,.75,1]);cb.solids.set_rasterized(False);cb.set_label('Bottleneck (a) / named-blocker ratio (b)')
# END ORIGINAL UPC ARTWORK.

# Reconstruct the original two figure-text lines to preserve the original export
# box and permit an exact before/after comparison. Only these artists are removed.
headline=fig.text(.1,.96,f'1,600 of 1,600 choices blocked; maximum = {float(best):.6f}',fontweight='bold',fontsize=11)
subtitle=fig.text(.1,.90,'Full feasibility requires > 1. Outline marks one maximum.',fontsize=8.5,color=gray)
# Compute the bounding box with the PDF renderer, rather than Agg's slightly
# different text metrics. This reproduces the frozen original PDF export box.
fig.set_dpi(72)
pdf_canvas=FigureCanvasPdf(fig)
pdf_renderer=_get_renderer(fig,print_method=pdf_canvas.print_pdf)
export_box=fig.get_tightbbox(pdf_renderer).padded(.05)

def geometry_snapshot():
 result=[]
 for ax in fig.axes:
  result.append({
   'position':list(ax.get_position().bounds),'xlim':list(ax.get_xlim()),'ylim':list(ax.get_ylim()),
   'xticks':list(map(float,ax.get_xticks())),'yticks':list(map(float,ax.get_yticks())),
   'xticklabels':[t.get_text() for t in ax.get_xticklabels()],
   'yticklabels':[t.get_text() for t in ax.get_yticklabels()],
   'xlabel':ax.get_xlabel(),'ylabel':ax.get_ylabel(),'title_left':ax.get_title(loc='left'),
   'texts':[{'text':t.get_text(),'position':list(t.get_position()),'size':float(t.get_fontsize())} for t in ax.texts],
   'patches':[{'bounds':list(p.get_bbox().bounds),'edge':list(p.get_edgecolor()),'linewidth':float(p.get_linewidth())} for p in ax.patches if isinstance(p,Rectangle)],
   'collections':[{'array_sha256':hashlib.sha256(np.asarray(c.get_array()).tobytes()).hexdigest() if c.get_array() is not None else None,
                   'coordinates_sha256':hashlib.sha256(c.get_coordinates().tobytes()).hexdigest() if hasattr(c,'get_coordinates') else None,
                   'color_limits':list(c.get_clim())} for c in ax.collections],
  })
 return result

before=geometry_snapshot()
meta={'Title':'upc conflict','Author':'','CreationDate':None,'ModDate':None}
fig.savefig(O/'upc_conflict_before.pdf',bbox_inches=export_box,metadata=meta)
removed=[headline.get_text(),subtitle.get_text()]
headline.remove();subtitle.remove()
fig.savefig(O/'upc_conflict.pdf',bbox_inches=export_box,metadata=meta)
after=geometry_snapshot()
assert before==after
plt.close(fig)

# Same-width figure previews and a paired before/after publication-size atlas.
mm=72/25.4
atlas=fitz.open()
preview_files=[]
for mode,cs in [('color',fitz.csRGB),('gray',fitz.csGRAY)]:
 page=atlas.new_page(width=210*mm,height=297*mm)
 page.insert_text((22*mm,15*mm),'UPC figure: two-line caption cleanup',fontsize=12)
 page.insert_text((22*mm,21*mm),'Each figure is shown at 166 mm width; data geometry and export box are unchanged.',fontsize=8)
 for variant,filename,top in [('before','upc_conflict_before.pdf',35),('after','upc_conflict.pdf',164)]:
  d=fitz.open(O/filename);pg=d[0];scale=166*mm/pg.rect.width
  pix=pg.get_pixmap(matrix=fitz.Matrix(scale*150/72,scale*150/72),colorspace=cs,alpha=False)
  name='upc_conflict_'+variant+'_166mm_'+mode+'.png';pix.save(O/name);preview_files.append(name)
  page.insert_text((22*mm,(top-5)*mm),('BEFORE' if variant=='before' else 'AFTER')+' - '+mode,fontsize=9)
  rect=fitz.Rect(22*mm,top*mm,188*mm,top*mm+pg.rect.height*scale)
  if mode=='color':page.show_pdf_page(rect,d,0)
  else:page.insert_image(rect,stream=pix.tobytes('png'))
  d.close()
atlas.set_metadata({'title':'UPC caption cleanup: before and after at 166 mm','author':''})
atlas.save(O/'UPC_before_after_166mm.pdf',garbage=4,deflate=True)
atlas.close()
qa={'scope':'Frozen-figure editorial reconstruction, not scientific analysis or new validation',
 'removed_figure_text':removed,'figure_size_inches':[6.75,4.35],
 'original_export_box_inches':list(export_box.bounds),'axes_data_and_labels_identical_before_after':before==after,
 'axes_snapshot':after,'frozen_inputs_sha256':EXPECTED,'previews':preview_files,
 'output_sha256':{n:hashlib.sha256((O/n).read_bytes()).hexdigest() for n in ['upc_conflict_before.pdf','upc_conflict.pdf','UPC_before_after_166mm.pdf']},
 'matplotlib_version':matplotlib.__version__,'numpy_version':np.__version__}
(O/'UPC_REDRAW_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
print(json.dumps({k:v for k,v in qa.items() if k in ['scope','removed_figure_text','figure_size_inches','original_export_box_inches','axes_data_and_labels_identical_before_after','output_sha256']},indent=2))
