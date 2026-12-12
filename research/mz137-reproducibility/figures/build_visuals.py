"""Redraw the locked three graphics using historical UPC inputs and locally regenerated Paderborn outputs. No model fit or new scientific calculation."""
from pathlib import Path
import hashlib, json, csv, io, zipfile, itertools
from fractions import Fraction as F
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
import argparse
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--out',type=Path,required=True)
ap.add_argument('--decisions',type=Path,help='DECISIONS.csv from full replay_mat.py')
ap.add_argument('--envelope',type=Path,help='OPTIMUM_ENVELOPE.json from replay_certificates.py')
args=ap.parse_args();O=args.out;O.mkdir(parents=True,exist_ok=False);Q=O
I=Path(__file__).resolve().parents[2]/'mz135-ep10'/'figure_revision'/'figures'/'inputs'
sha=lambda b:hashlib.sha256(b).hexdigest()
records={};inventory={}
def readcsv(n,h):
 f=I/n;b=f.read_bytes();assert sha(b)==h;records[n]=h;return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
# Input arrays and coordinates remain fixed; before/after snapshot is purely graphical.
def snap(fig):
 result=[]
 for ax in fig.axes:
  result.append({'xlim':list(ax.get_xlim()),'ylim':list(ax.get_ylim()),'xscale':ax.get_xscale(),'yscale':ax.get_yscale(),'xticks':ax.get_xticks().tolist(),'yticks':ax.get_yticks().tolist(),'xticklabels':[t.get_text() for t in ax.get_xticklabels()],'yticklabels':[t.get_text() for t in ax.get_yticklabels()],'xlabel':ax.get_xlabel(),'ylabel':ax.get_ylabel(),'title':ax.get_title(loc='left'),'lines':[{'x':np.asarray(l.get_xdata()).tolist(),'y':np.asarray(l.get_ydata()).tolist(),'style':l.get_linestyle(),'marker':l.get_marker()} for l in ax.lines], 'collections':[{'offsets':np.asarray(c.get_offsets()).tolist(),'array':None if c.get_array() is None else np.asarray(c.get_array()).tolist(),'paths':[sha(np.asarray(path.vertices,dtype=float).tobytes()) for path in c.get_paths()]} for c in ax.collections],'patches':[p.get_path().vertices.tolist() for p in ax.patches],'texts':[t.get_text() for t in ax.texts]})
 return result

def style(fig):
 for ax in fig.axes:
  for sp in ax.spines.values():
   if sp.get_visible(): sp.set_color('#151515');sp.set_linewidth(1.15)
  ax.tick_params(axis='both',which='major',color='#151515',labelcolor='#151515',width=1.05)
  for t in ax.get_xticklabels()+ax.get_yticklabels(): t.set_fontweight('medium');t.set_color('#151515')
  for t in [ax.xaxis.label,ax.yaxis.label]: t.set_color('#151515');t.set_fontweight('medium')
  for l in ax.lines:
   # only data/threshold/region lines, preserve linestyle, marker, and coordinates
   if l.get_linestyle() not in ('None','none',''):
    if l.get_color()!='#9ca9af': l.set_linewidth(l.get_linewidth()*1.18)
  for leg in [ax.get_legend()]:
   if leg:
    for t in leg.get_texts():t.set_color('#151515')
 for leg in fig.legends:
  for t in leg.get_texts():t.set_color('#151515')

def finish(fig,name,tight=False,spacing=None):
 fig.canvas.draw();old=snap(fig);style(fig)
 if spacing: spacing(fig)
 fig.canvas.draw();new=snap(fig)
 assert old==new,name
 inventory[name]={'data_artist_snapshot_sha256':sha(json.dumps(old,sort_keys=True).encode()),'style_only_artist_data_exact':True,'axes_count':len(fig.axes)}
 kw={'bbox_inches':'tight','pad_inches':.05} if tight else {}
 fig.savefig(O/f'{name}.pdf',metadata={'Creator':'Matplotlib (source-faithful figure presentation)','CreationDate':None,'ModDate':None},**kw)
 inventory[name]['new_pdf_sha256']=sha((O/f'{name}.pdf').read_bytes());plt.close(fig)

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42,'axes.labelsize':9,'axes.titlesize':10,'legend.fontsize':8,'hatch.linewidth':.35,'axes.titleweight':'bold'})
ink='#172d42';teal='#007f75';blue='#205b80';gold='#b35b21';gray='#526676'
# Figure 1: same exact constructed geometry, explicitly retained joins.
a=[(1,4),(4,1)];b=[(2,3),(3,2)];w=[(2,4),(4,2)];joins=[(2,4),(3,4),(4,3),(4,2)]
fig,axs=plt.subplots(1,2,figsize=(6.8,3.45),sharex=True,sharey=True);fig.subplots_adjust(left=.09,right=.99,bottom=.24,top=.91,wspace=.22)
for ax,t in zip(axs,['(a) Channelwise relaxation','(b) Coherent joins']):
 ax.set(xlim=(0,5.3),ylim=(0,5.3),aspect='equal',xlabel='Squared radius $r_1$',ylabel='Squared radius $r_2$');ax.set_title(t,loc='left');ax.set_facecolor('#e6f0f2')
 for x,y,ww,hh in [(2,4,2,1.3),(4,2,1.3,3.3)]:ax.add_patch(Rectangle((x,y),ww,hh,facecolor='#f5e6db',edgecolor='#c48b63',hatch='///',linewidth=0,zorder=0))
 ax.plot([2,2,4,4,5.3],[5.3,4,4,2,2],ls='--',c=gold,lw=1.2)
 ax.grid(alpha=.18);ax.scatter(*np.array(w).T,c=gold,marker='X',s=65,zorder=5,edgecolor='white',lw=.6)
axs[0].scatter(*np.array(a).T,c=blue,s=45,zorder=5);axs[0].scatter(*np.array(b).T,c=teal,marker='s',s=45,zorder=5)
axs[0].scatter(2,2,marker='D',s=60,facecolor='white',edgecolor=ink,zorder=6);axs[0].annotate('Optimistic minimum\n(2, 2)',(2,2),(.22,.55),arrowprops={'arrowstyle':'->','color':gray},fontsize=8.5)
axs[1].scatter(*np.array(joins).T,s=100,facecolor='none',edgecolor=ink,lw=1.4,zorder=6);axs[1].annotate('All four joins admit\na wrong exemplar',(3,4),(.25,.5),arrowprops={'arrowstyle':'->','color':gray},fontsize=8.5)
handles=[Line2D([],[],marker='o',color=blue,ls='',label='True option: target 1'),Line2D([],[],marker='s',color=teal,ls='',label='True option: target 2'),Line2D([],[],marker='X',color=gold,ls='',label='Wrong exemplar'),Line2D([],[],marker='o',mfc='none',mec=ink,ls='',label='Coherent join'),Patch(facecolor='#e6f0f2',label='Wrong-excluding region'),Patch(facecolor='#f5e6db',edgecolor='#c48b63',hatch='///',label='Wrong-admitting region')]
fig.legend(handles=handles,ncol=3,loc='lower center',bbox_to_anchor=(.5,.005),frameon=False,columnspacing=1.0)
finish(fig,'coherent_geometry',tight=True)
# Figure 2: load precomputed assignment display ratios, original eight compact witness display transformations.
grid=readcsv('upc_grid_exact.csv','6983471f842fe45857e2d264f68f27edfd8f3cd53de1b02162da763510ab2b59');compact=readcsv('compact_upc_conflict.csv','974d904b695947b994a72cc1e93300ca4c6159b369076d17b99fd0b63c38035a')
G=np.empty((40,40));
for row in grid:G[int(row['exemplar_19']),int(row['exemplar_28'])]=float(row['display_ratio'])
# Archived original marked assignment, not selection of a new maximum.
mi,mj=9,0
cs=[9,10,30,33];ct=[0,31];C=np.empty((4,2));txt={}
for row in compact:
 i=cs.index(int(row['true_template_a']));j=ct.index(int(row['true_template_b']));v=float(max(F(x,y) for x,y in zip(json.loads(row['wrong_distance']),json.loads(row['joined_radius'])))); C[i,j]=v;txt[i,j]=f"S1:{row['wrong_template']}\n{v:.3f}"
plt.rcParams.update({'font.size':8.5,'axes.labelsize':8.5,'axes.titlesize':9.3})
fig=plt.figure(figsize=(6.54,3.35));gs=fig.add_gridspec(2,2,width_ratios=[1.2,.80],height_ratios=[1,.065],left=.135,right=.965,top=.91,bottom=.16,wspace=.30,hspace=.46);ax=fig.add_subplot(gs[0,0]);bx=fig.add_subplot(gs[0,1]);cx=fig.add_subplot(gs[1,:]);norm=plt.Normalize(0,1);cmap='viridis'
m=ax.pcolormesh(np.arange(41)-.5,np.arange(41)-.5,G,cmap=cmap,norm=norm,rasterized=False,shading='flat');ax.set_aspect('equal');ax.invert_yaxis();ax.set(xticks=[0,9,19,29,39],yticks=[0,9,19,29,39],xlabel='Exemplar for target 28',ylabel='Exemplar for target 19');ax.set_title('(a) All 1,600 assignments',loc='left',pad=6)
ax.add_patch(Rectangle((mj-.5,mi-.5),1,1,fc='none',ec='white',lw=1.6));ax.add_patch(Rectangle((mj-.5,mi-.5),1,1,fc='none',ec=ink,lw=.5))
bx.pcolormesh(np.arange(3)-.5,np.arange(5)-.5,C,cmap=cmap,norm=norm,rasterized=False,edgecolors='white',lw=.7);bx.invert_yaxis();bx.set(xticks=[0,1],xticklabels=ct,yticks=range(4),yticklabels=cs,xlabel='Exemplar for target 28',ylabel='Exemplar for target 19');bx.set_aspect('equal');bx.set_title('(b) Eight option pairs',loc='left',pad=6)
for (i,j),s in txt.items():bx.text(j,i,s,ha='center',va='center',fontsize=8.2,color=ink)
cb=fig.colorbar(m,cax=cx,orientation='horizontal',ticks=[0,.25,.5,.75,1]);cb.solids.set_rasterized(False);cb.set_label('Bottleneck ratio (a) / named-blocker ratio (b); exclusion fails at 1 or below',labelpad=2,fontsize=8);cb.ax.tick_params(labelsize=8)
finish(fig,'upc_conflict')
# Figure 3: exact archived scores and fold bounds, no fitting or recomputation.
if bool(args.decisions)!=bool(args.envelope): raise ValueError('Supply both --decisions and --envelope for Figure 3, or neither for Figures 1 and 2 only')
if not args.decisions:
 (Q/'figure_fidelity.json').write_text(json.dumps({'sources_sha256':records,'figures':inventory,'scope':'Figures 1 and 2 only; no bearing output supplied.'},indent=2))
 print(json.dumps(inventory,indent=2));raise SystemExit(0)
d=list(csv.DictReader(args.decisions.open())); E=json.loads(args.envelope.read_text());f=E['folds'];q=lambda r:F(r['reduced_score']);cut=F(50083547735,312805992);floor=F(238583977098,796615603)
records['local_decisions_sha256']=sha(args.decisions.read_bytes());records['local_envelope_sha256']=sha(args.envelope.read_bytes())
bs=['K004','K005','K006','KA15','KA16','KA22','KA30','KB23','KB24','KB27','KI14','KI16','KI17','KI18','KI21'];g={b:[r for r in d if r['bearing']==b] for b in bs};idx={(r['scope'],r['bearing']):r for r in f};scopes=['new_only','prior_panel_plus_new']
# Use original figure draw code only, excluding all prior validation calculations. Same arrays, points, offsets, labels and axes.
rust='#a55524';gray='#536676'
assert [len(g[b]) for b in bs]==[20 if b!='KI16' else 19 for b in bs] and len(idx)==30
fig,(ax,bx)=plt.subplots(1,2,figsize=(6.54,5.48),sharey=True,gridspec_kw={'width_ratios':[1.22,1],'wspace':.19});fig.subplots_adjust(left=.145,right=.975,bottom=.44,top=.945)
for panel in (ax,bx):
 panel.set_ylim(14.65,-.75);panel.axhspan(-.5,2.5,color='#edf4f7',zorder=-2);panel.axhline(2.5,color='#9ca9af',lw=.7);panel.grid(axis='x',color='#e3e7ea',lw=.5,zorder=-1);panel.set_axisbelow(True)
# Panel (a) all admitted scores, with deterministic vertical offsets only for visibility.
for i,b in enumerate(bs):
 r=sorted(g[b],key=lambda r:int(r['file'].rsplit('_',1)[-1].split('.')[0]));v=np.array([float(q(x)) for x in r]);offset=np.linspace(-.20,.20,len(r));color=blue if i<3 else gray;ax.scatter(v,i+offset,s=8.5,marker='o' if i<3 else 'x',color=color,alpha=.80,linewidths=.6,zorder=3)
ax.axvline(float(cut),color=ink,ls='--',lw=1.05);ax.axvline(float(floor),color=rust,ls=':',lw=1.55);ax.set_xscale('log');ax.set_xlim(.22,7000);ax.set_xticks([.3,3,30,300,3000]);ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:g}'));ax.minorticks_off();ax.set_xlabel('Reduced-channel score $q$ (log scale)');ax.set_title('(a) Frozen scores',loc='left');ax.set_yticks(range(15),[b+('†' if b=='KI16' else '') for b in bs]);ax.set_ylabel('Physical bearing identity');ax.tick_params(axis='y',length=0,pad=4)
# Panel (b) interval endpoints from the stored exact envelope. Separate scopes by offset.
for i,b in enumerate(bs):
 for s,dy,col,ls,mark in [(scopes[0],-.19,blue,'-','|'),(scopes[1],.19,teal,'--','|')]:
  r=idx[s,b];lo,hi=int(r['accept_min']),int(r['accept_max']);bx.plot([lo,hi],[i+dy,i+dy],ls=ls,color=col,lw=1.8,solid_capstyle='round',zorder=2);bx.plot([lo,hi],[i+dy,i+dy],ls='none',marker=mark,ms=5,color=col,mew=1.25,zorder=3)
 bx.plot(int(idx[scopes[0],b]['r5_accepted']),i,'D',color=ink,markersize=3.7,zorder=4)
bx.set_xlim(-1,21);bx.set_xticks([0,5,10,15,20]);bx.set_xlabel('Held acceptances (count)');bx.set_title('(b) Optimal-set ranges',loc='left');bx.tick_params(axis='y',left=False,labelleft=False);bx.spines['left'].set_visible(False)
# Separate concise legends; labels define scopes and threshold provenance.
ax.legend(handles=[Line2D([],[],marker='o',color=blue,ls='none',markersize=4,label='Source healthy'),Line2D([],[],marker='x',color=gray,ls='none',markersize=4,label='Source damaged'),Line2D([],[],color=ink,ls='--',label='Frozen cutoff (160.11)'),Line2D([],[],color=rust,ls=':',label='Min. damage score (299.50)')],loc='upper left',bbox_to_anchor=(-.03,-.175),frameon=False,ncol=1,handlelength=1.8,fontsize=7.5,borderaxespad=0,labelspacing=.22)
bx.legend(handles=[Line2D([],[],color=blue,lw=1.8,label='Additional only'),Line2D([],[],color=teal,lw=1.8,ls='--',label='Earlier + additional'),Line2D([],[],color=ink,marker='D',ls='none',markersize=4,label='Selected free pair (both)')],loc='upper left',bbox_to_anchor=(0,-.16),frameon=False,fontsize=7.5,borderaxespad=0,handlelength=1.8,labelspacing=.22)
# Focused linear view of the same three explanatory bearing groups. All
# recordings of these groups are shown; this is not a second experiment.
zoom=fig.add_axes([.145,.077,.83,.143]);zb=['K004','K005','KA30'];zoom.set_ylim(2.55,-.55)
zoom.axhspan(-.5,1.5,color='#edf4f7',zorder=-2);zoom.axhline(1.5,color='#9ca9af',lw=.7)
zoom.grid(axis='x',color='#e3e7ea',lw=.5);zoom.set_axisbelow(True)
for i,b in enumerate(zb):
    rr=sorted(g[b],key=lambda r:int(r['file'].rsplit('_',1)[-1].split('.')[0]));v=np.array([float(q(x)) for x in rr]);assert len(v)==20
    offset=np.linspace(-.18,.18,len(rr));zoom.scatter(v,i+offset,s=13,marker='o' if i<2 else 'x',color=blue if i<2 else gray,alpha=.85,linewidths=.7,zorder=3)
zoom.axvline(float(cut),color=ink,ls='--',lw=1.05);zoom.axvline(float(floor),color=rust,ls=':',lw=1.55)
zoom.set(xlim=(145,380),xticks=[150,200,250,300,350],yticks=range(3),yticklabels=zb,xlabel='Reduced-channel score $q$ (linear scale)');zoom.tick_params(axis='y',length=0,pad=4)
zoom.set_title('(c) Threshold detail: same 60 recordings from three bearings',loc='left',fontsize=9.3,pad=4)
# More physical gap between the upper legend area and panel (c); exact scales, data, offsets retained.
def space3(fig):
 fig.set_size_inches(6.54,5.85,forward=True);fig.subplots_adjust(left=.145,right=.975,bottom=.46,top=.945)
 # Keep panel (c) the same horizontal limits and modestly enlarge its lower area.
 zoom.set_position([.145,.075,.83,.135])
finish(fig,'paderborn_transfer',spacing=space3)
(Q/'figure_fidelity.json').write_text(json.dumps({'sources_sha256':records,'figures':inventory,'scope':'Original source data and labels; plotting only, no model fit or new numerical study. Compact ratios are original display transformation; coordinates, curves, scales and ticks compared within drawing. Original PDF artwork retained for comparison.'},indent=2))
print(json.dumps(inventory,indent=2))
