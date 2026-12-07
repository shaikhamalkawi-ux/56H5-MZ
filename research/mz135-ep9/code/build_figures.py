"""EP3: render selected figures from archived exact ledgers; no refitting or new observations.
Usage: python build_figures.py INPUT_DIR OUTPUT_DIR. Inputs copied with provenance/hashes in figure audit.
"""
from pathlib import Path
import sys, json, csv, itertools
from fractions import Fraction
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch, Patch
from matplotlib.lines import Line2D
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.ticker import FixedLocator, FixedFormatter
I=Path(sys.argv[1]);O=Path(sys.argv[2]);O.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42,'axes.labelsize':9,'axes.titlesize':10,'legend.fontsize':8,'hatch.linewidth':.35,'axes.titleweight':'bold'})
ink='#172d42';teal='#007f75';blue='#205b80';gold='#b35b21';gray='#526676';light='#eaf2f4'
qa={}
def save(fig,name):
 fig.savefig(O/(name+'.pdf'),bbox_inches='tight',pad_inches=.05,metadata={'Title':name.replace('_',' '),'Author':'','CreationDate':None,'ModDate':None});plt.close(fig)
# Constructed example from main Fig. 1; no experimental data.
a=[(1,4),(4,1)];b=[(2,3),(3,2)];w=[(2,4),(4,2)];joins=[tuple(map(max,zip(x,y))) for x,y in itertools.product(a,b)]
assert all(any(all(x<=y for x,y in zip(z,j)) for z in w) for j in joins)
fig,axs=plt.subplots(1,2,figsize=(6.8,3.45),sharex=True,sharey=True);fig.subplots_adjust(left=.09,right=.99,bottom=.24,top=.91,wspace=.22)
for ax,t in zip(axs,['(a) Channelwise relaxation','(b) Coherent joins']):
 ax.set(xlim=(0,5.3),ylim=(0,5.3),aspect='equal',xlabel='Squared radius $r_1$',ylabel='Squared radius $r_2$');ax.set_title(t,loc='left');ax.set_facecolor('#e6f0f2')
 # Two disjoint shaded rectangles form the exact union of upward wrong orthants.
 for x,y,ww,hh in [(2,4,2,1.3),(4,2,1.3,3.3)]:ax.add_patch(Rectangle((x,y),ww,hh,facecolor='#f5e6db',edgecolor='#c48b63',hatch='///',linewidth=0,zorder=0))
 ax.plot([2,2,4,4,5.3],[5.3,4,4,2,2],ls='--',c=gold,lw=1.2)
 ax.grid(alpha=.18);ax.scatter(*np.array(w).T,c=gold,marker='X',s=65,zorder=5,edgecolor='white',lw=.6)
axs[0].scatter(*np.array(a).T,c=blue,s=45,zorder=5);axs[0].scatter(*np.array(b).T,c=teal,marker='s',s=45,zorder=5)
axs[0].scatter(2,2,marker='D',s=60,facecolor='white',edgecolor=ink,zorder=6);axs[0].annotate('Optimistic minimum\n(2, 2)',(2,2),(.22,.55),arrowprops={'arrowstyle':'->','color':gray},fontsize=8.5)
axs[1].scatter(*np.array(joins).T,s=100,facecolor='none',edgecolor=ink,lw=1.4,zorder=6);axs[1].annotate('All four joins admit\na wrong exemplar',(3,4),(.25,.5),arrowprops={'arrowstyle':'->','color':gray},fontsize=8.5)
handles=[Line2D([],[],marker='o',color=blue,ls='',label='True option: target 1'),Line2D([],[],marker='s',color=teal,ls='',label='True option: target 2'),Line2D([],[],marker='X',color=gold,ls='',label='Wrong exemplar'),Line2D([],[],marker='o',mfc='none',mec=ink,ls='',label='Coherent join'),Patch(facecolor='#e6f0f2',label='Wrong-excluding region'),Patch(facecolor='#f5e6db',edgecolor='#c48b63',hatch='///',label='Wrong-admitting region')]
fig.legend(handles=handles,ncol=3,loc='lower center',bbox_to_anchor=(.5,.005),frameon=False,columnspacing=1.0);save(fig,'coherent_geometry');qa['constructed_joins']=len(joins)
# Explicit decision loop, separate membership premise.
fig,ax=plt.subplots(figsize=(7,3.7));ax.set_xlim(0,10);ax.set_ylim(0,6);ax.axis('off')
def box(x,y,w,h,s,fc='white',ec=ink):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.025,rounding_size=.08',fc=fc,ec=ec,lw=1));ax.text(x+w/2,y+h/2,s,ha='center',va='center',fontsize=8.4,color=ink)
def ar(x,y,xx,yy,s='',pos=None):
 ax.add_patch(FancyArrowPatch((x,y),(xx,yy),arrowstyle='-|>',mutation_scale=11,lw=1,color=gray,shrinkA=1,shrinkB=1));
 if s:ax.text(*(pos or ((x+xx)/2,(y+yy)/2)),s,fontsize=8,color=gray,ha='center',va='center',bbox=dict(fc='white',ec='none',pad=1))
box(3.1,5.2,3.8,.6,'Fixed library, features\nand bounds',light);box(.2,3.95,3.9,.8,'Pair-separating subset\nConditional label contract',light);box(5.1,3.95,4.25,.8,'Read next channel; update set\nFull-reference contract',light);ar(4.1,5.2,2.2,4.75);ar(5.9,5.2,7.2,4.75)
box(.2,2.35,3.9,.9,'Unique label only if full-model\nmembership is established');ar(2.15,3.95,2.15,3.25,'Membership premise',(2.15,3.6))
box(6.0,2.78,2.45,.67,'Set empty?');ar(7.22,3.95,7.22,3.45)
box(4.35,1.57,1.8,.73,'Stop: empty set','#e8f1ed',teal);ar(6.35,2.78,5.25,2.30,'Yes',(5.6,2.61))
box(7.0,1.57,2.35,.73,'All channels read?');ar(7.95,2.78,8.2,2.30,'No',(8.54,2.57))
box(6.45,.27,2.9,.72,'Return full set','#e8f1ed',teal);ar(8.18,1.57,7.90,.99,'Yes',(7.63,1.29))
# The loop is outside the boxes; it never stops on a singleton alone.
ax.plot([9.35,9.75,9.75],[1.94,1.94,4.35],c=gray,lw=1);ar(9.75,4.35,9.35,4.35);ax.text(9.70,3.05,'No: continue',ha='right',va='center',rotation=90,color=gray,fontsize=8)
ax.text(.2,1.47,'Pair separation alone does not\nestablish full-model membership.',fontsize=8.5,color=gray,va='top');save(fig,'workflow')
# Exact 40x40 grid, original integer distance ledgers and original 8 compact witnesses.
rows=list(csv.DictReader(open(I/'upc_two_targets.csv')));assert len(rows)==2
A,B=[np.asarray(json.loads(r['correct']),dtype=np.int64) for r in rows];W=np.vstack([np.array(json.loads(r['wrong']),dtype=np.int64) for r in rows]);assert A.shape==B.shape==(40,3) and W.shape==(80,3)
G=np.empty((40,40));exact=[]
for i,j in itertools.product(range(40),repeat=2):
 p=np.maximum(A[i],B[j]);assert np.all(p>0)
 g=min(max(Fraction(int(d),int(r)) for d,r in zip(v,p)) for v in W);G[i,j]=float(g);exact.append((i,j,g))
assert all(g<=1 for _,_,g in exact);best=max(g for _,_,g in exact);assert best==Fraction(118648728968511,119747212457750)
maxcells=[(i,j) for i,j,g in exact if g==best];C=pd.read_csv(I/'compact_upc_conflict.csv'); assert len(C)==8
compact=np.zeros((4,2));cs=[9,10,30,33];ct=[0,31];labels={}
for r in C.itertuples():
 p=json.loads(r.joined_radius);w=json.loads(r.wrong_distance);i=cs.index(r.true_template_a);j=ct.index(r.true_template_b);assert p==np.maximum(A[r.true_template_a],B[r.true_template_b]).tolist();g=max(Fraction(d,q) for d,q in zip(w,p));assert g<=1;compact[i,j]=float(g);labels[i,j]=f'S1:{r.wrong_template}\n{float(g):.3f}'
fig=plt.figure(figsize=(6.75,4.35));gs=fig.add_gridspec(2,2,width_ratios=[1.35,.76],height_ratios=[1,.065],left=.1,right=.97,top=.82,bottom=.15,wspace=.36,hspace=.46);a=fig.add_subplot(gs[0,0]);b=fig.add_subplot(gs[0,1]);cax=fig.add_subplot(gs[1,:]);cmap=plt.get_cmap('viridis');norm=plt.Normalize(0,1)
# pcolormesh with rasterized=False generates native vector paths, including colorbar.
mesh=a.pcolormesh(np.arange(41)-.5,np.arange(41)-.5,G,cmap=cmap,norm=norm,rasterized=False,shading='flat');a.set_aspect('equal');a.invert_yaxis();a.set(xticks=[0,9,19,29,39],yticks=[0,9,19,29,39],xlabel='Exemplar for target 28',ylabel='Exemplar for target 19');a.set_title('(a) Full assignment grid',loc='left')
# Mark one attaining assignment, as in original, rather than covering ties.
i,j=maxcells[0];a.add_patch(Rectangle((j-.5,i-.5),1,1,fc='none',ec='white',lw=1.5));a.add_patch(Rectangle((j-.5,i-.5),1,1,fc='none',ec=ink,lw=.45))
b.pcolormesh(np.arange(3)-.5,np.arange(5)-.5,compact,cmap=cmap,norm=norm,rasterized=False,shading='flat',edgecolors='white',lw=.6);b.invert_yaxis();b.set(xticks=[0,1],xticklabels=ct,yticks=range(4),yticklabels=cs,xlabel='Target 28 exemplar',ylabel='Target 19 exemplar');b.set_title('(b) Minimal joins',loc='left');b.set_aspect('equal')
for (i,j),t in labels.items():b.text(j,i,t,ha='center',va='center',fontsize=8.3,color=ink)
cb=fig.colorbar(mesh,cax=cax,orientation='horizontal',ticks=[0,.25,.5,.75,1]);cb.solids.set_rasterized(False);cb.set_label('Bottleneck (a) / named-blocker ratio (b)')
fig.text(.1,.96,f'1,600 of 1,600 choices blocked; maximum = {float(best):.6f}',fontweight='bold',fontsize=11);fig.text(.1,.90,'Full feasibility requires > 1. Outline marks one maximum.',fontsize=8.5,color=gray);save(fig,'upc_conflict');qa['upc_assignments']=len(exact);qa['upc_max_exact']=str(best);qa['upc_compact']=len(C)
pd.DataFrame([(i,j,str(g),float(g)) for i,j,g in exact],columns=['exemplar_19','exemplar_28','bottleneck_exact','display_ratio']).to_csv(O/'upc_grid_exact.csv',index=False)
# Arithmetic-stability display from locked MZ81 ledger.
d=pd.read_csv(I/'robustness.csv');assert len(d)==60;assert (d.critical_relative_percent>d.rounding_bound_percent).all();m=(d.critical_relative_percent/d.rounding_bound_percent).min();assert round(m,3)==15.519
fig,axs=plt.subplots(1,2,figsize=(6.8,3.25),gridspec_kw={'width_ratios':[3.25,1.35]},sharey=True);fig.subplots_adjust(left=.11,right=.985,top=.82,bottom=.25,wspace=.18)
for ax,scope,title,n in zip(axs,['infeasible_core','feasible_full'],['(a) Infeasible cores','(b) Feasible ledgers'],[52,8]):
 x=d[d.scope==scope].copy()
 if len(x)!=n:x=d[d.scope!='infeasible_core'].copy() if n==8 else x
 assert len(x)==n
 x['source']=np.where(x.case.str.startswith('UPC'),'UPC','Ljubljana');pos=0;xt=[];xl=[]
 for src,col in [('UPC',blue),('Ljubljana',teal)]:
  q=x[x.source==src].sort_values('critical_relative_percent');p=np.arange(pos,pos+len(q));ax.vlines(p,q.rounding_bound_percent,q.critical_relative_percent,color=col,alpha=.45,lw=.8);ax.scatter(p,q.critical_relative_percent,c=col,s=15,marker='o',zorder=3);ax.scatter(p,q.rounding_bound_percent,c=col,s=16,marker='x',zorder=3);xt.append(p.mean());xl.append(f'{src}\n(n={len(q)})');pos+=len(q)+1
 ax.set_yscale('log');ax.set_ylim(1e-5,150);ax.set_xticks(xt,xl);ax.set_title(f'{title} ({n})',loc='left');ax.grid(axis='y',alpha=.18);ax.tick_params(axis='x',length=0)
axs[0].set_ylabel('Relative distance perturbation (%)');fig.text(.11,.95,'Minimum critical-boundary / quantization-bound ratio = 15.52×',fontsize=9.6,fontweight='bold');fig.legend(handles=[Line2D([],[],marker='o',color=gray,ls='',label='Critical boundary'),Line2D([],[],marker='x',color=gray,ls='',label='Conditional quantization bound')],loc='lower center',ncol=2,frameon=False,bbox_to_anchor=(.5,.025));save(fig,'robustness_cases');qa['arithmetic_rows']=len(d)
# Ljubljana exact source replays from archived prefixes.
l=pd.read_csv(I/'applied_replay_ledger.csv');assert len(l)==84;fig,axs=plt.subplots(3,1,figsize=(6.8,5.25),sharey=True);fig.subplots_adjust(left=.13,right=.97,top=.85,bottom=.12,hspace=.65)
colors=[blue,teal,gold];marks=['o','s','^'];styles=['-','--','-.'];states=['H','J1_10','J1_5'];titles=['(a) Healthy: empty at read 3 (DOF 23)','(b) Represented J1 10 mm: J1 retained through read 24','(c) Withheld J1 5 mm: empty at read 1']
for ax,state,t,n in zip(axs,states,titles,[3,24,1]):
 z=l[l.source_state==state];assert z.read_index.nunique()==n;ax.set_yscale('log');ax.set_ylim(.045,100);ax.axhspan(.045,1,color='#e7f2ed',zorder=0);ax.axhline(1,c=gray,ls=':',lw=1);ax.set_title(t,loc='left',fontsize=9.5);ax.grid(axis='y',alpha=.15);ax.set_xlim((.6,3.4) if n==3 else (.5,24.5) if n==24 else (.65,2.0));ax.set_xticks([1,2,3] if n==3 else [1,4,8,12,16,20,24] if n==24 else [1]);ax.yaxis.set_major_locator(FixedLocator([.1,1,10]));ax.yaxis.set_major_formatter(FixedFormatter(['0.1','1','10']))
 for i,can in enumerate(['H','J1','J2']):
  q=z[z.candidate==can].sort_values('read_index');v=np.maximum.accumulate(q.distance_squared/q.bound_squared);assert np.allclose(v,q.prefix_max_ratio,rtol=1e-13);ax.plot(q.read_index,v,c=colors[i],marker=marks[i],ms=3.7,ls=styles[i],lw=1.3)
  if n==1:ax.annotate(f'{v.iloc[0]:.2f}',(1,v.iloc[0]),xytext=(1.42,[2.4,12,5.5][i]),textcoords='data',fontsize=8,color=colors[i],arrowprops=dict(arrowstyle='-',color=colors[i],lw=.6),va='center')
  if state=='H' and can=='H':ax.annotate('1.48',(3,v.iloc[-1]),xytext=(2.65,4.0),arrowprops=dict(arrowstyle='->',color=blue),color=blue,fontsize=8,ha='right')
  if state=='J1_10' and can=='J1':ax.annotate('0.939',(24,v.iloc[-1]),xytext=(20,.18),arrowprops=dict(arrowstyle='-',color=teal),color=teal,fontsize=8)
fig.text(.018,.48,'Prefix maximum of squared distance / bound',rotation=90,va='center',fontsize=9);fig.text(.55,.04,'Read index in the archived geometry order',ha='center',fontsize=9);fig.legend(handles=[Line2D([],[],c=colors[i],ls=styles[i],marker=marks[i],label=can) for i,can in enumerate(['H exemplar','J1 exemplar','J2 exemplar'])]+[Line2D([],[],c=gray,ls=':',label='Bound = 1')],ncol=4,loc='upper center',bbox_to_anchor=(.54,.99),frameon=False);save(fig,'applied_replay');qa['replay_rows']=len(l)
# Matched outcomes, original UPC fixed-order test/unknown summaries.
s=pd.read_csv(I/'matched_summary.csv');s=s[(s.order=='fixed') & (s.cohort.isin(['test','unknown']))];settings=['matched_0.8','matched_0.9','matched_0.95','matched_1.0'];labs=['39/48','44/48','46/48','48/48'];fig,axs=plt.subplots(1,3,figsize=(6.8,2.95));fig.subplots_adjust(left=.09,right=.98,bottom=.36,top=.81,wspace=.45);x=np.arange(4)
curves={}
for method,name,col,mark in [('MZ','Compatibility',teal,'o'),('nearest_sum','Nearest-sum',gold,'s'),('nearest_max','Nearest-max',blue,'x')]:
 vals=[]
 for t in settings:
  if method=='nearest_max':
   # Eq. (maxid): identical empty/rejection and read counts, not independent matched classification results.
   vals.append([-1,*curves['MZ'][settings.index(t),1:].tolist()]);continue
  v=s[(s.method==method)&(s.setting==t)];assert v.events.sum()==260;vals.append([int(v[v.cohort=='test'].correct.sum()),int(v[v.cohort=='unknown']['empty'].sum()),int(v.reads.sum())])
 curves[method]=np.array(vals);assert len(vals)==4
 for k,ax in enumerate(axs):
  if k==0 and method=='nearest_max':continue
  ax.plot(x,curves[method][:,k],c=col,marker=mark,ms=5,lw=0 if method=='nearest_max' else 1.5,ls='' if method=='nearest_max' else '-',label=name,zorder=5 if method=='nearest_max' else 3)
assert np.array_equal(curves['MZ'][:,1:],curves['nearest_max'][:,1:]);assert curves['MZ'][0].tolist()==[105,100,556] and curves['nearest_sum'][0].tolist()==[106,100,697]
for ax,t,lim,yt in zip(axs,['(a) Correct unique\nknown-state outcomes','(b) Withheld S3\nempty outcomes','(c) Archived\naxis reads'],[160,100,780],[[0,80,160],[0,50,100],[0,390,780]]):
 ax.set_title(t,loc='left',fontsize=9);ax.set_xticks(x,labs,rotation=35,ha='right');ax.set_ylim(0,lim*1.055);ax.set_yticks(yt);ax.grid(axis='y',alpha=.18)
axs[2].axhline(780,c=gray,ls=':',lw=.8,zorder=1)
fig.text(.54,.12,'Calibration admission per node',ha='center',fontsize=9);fig.legend(handles=[Line2D([],[],c=teal,marker='o',label='Compatibility'),Line2D([],[],c=gold,marker='s',label='Nearest-sum'),Line2D([],[],c=blue,marker='x',ls='',label='Nearest-max (b,c; coincident)')],loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.5,.005),fontsize=8);save(fig,'matched');qa['matched_curves']={k:v.tolist() for k,v in curves.items()}
# New figure: disjoint panels, full-axis base-grid, all tested speed pairs.
r=pd.read_csv(I/'ross_summary.csv');s=pd.read_csv(I/'saar_summary.csv');r=r[r.grid=='base'];s=s[s.grid=='base'];f=['RMS','KURTOSIS','CENTROID_HZ','CENTROID_ORDER','BAND_ENERGY_FRACTION'];names=['RMS','Kurtosis','Centroid (Hz)','Centroid order','Band fraction'];rmat=np.array([[int(r[(r.feature==k)&(r.scenario==sc)].retention_ceiling.iloc[0]) for sc in ['AB_COMMON','CD_COMMON']] for k in f[:4]]);assert rmat.tolist()==[[0,4],[4,4],[2,4],[2,4]]
pairs=list(itertools.combinations([85,392,706,969],2));bearings=[10,20,30];mat=np.empty((5,18),int);rs=[]
for i,k in enumerate(f):
 for b,j in itertools.product(bearings,range(6)):
  lo,hi=pairs[j];sc=f'B{b}_{lo}_{hi}_RECIPROCAL';q=s[(s.feature==k)&(s.scenario==sc)];assert len(q)==1 and int(q.n_targets.iloc[0])==4;v=int(q.retention.iloc[0]);assert int(q.feasible.iloc[0])==(v==4);mat[i,bearings.index(b)*6+j]=v;rs.append({'feature':k,'bearing':b,'speed_1':lo,'speed_2':hi,'retention':v,'n_targets':4})
assert (mat==4).sum(axis=1).tolist()==[3,7,4,4,6];assert s[s.scenario=='ALL_BEARINGS_COMMON'].retention.tolist()==[4,12,4,2,14];pd.DataFrame(rs).to_csv(O/'rotation_plot_cells.csv',index=False)
fig=plt.figure(figsize=(7.0,5.4));gs=fig.add_gridspec(2,2,left=.16,right=.98,top=.88,bottom=.17,hspace=1.0,wspace=.38,height_ratios=[1,1.25]);axes=[fig.add_subplot(gs[0,0]),fig.add_subplot(gs[0,1])];fig.text(.02,.98,'(a) ROSS numerical rotor — all six virtual channels',fontsize=10,fontweight='bold',va='top')
for j,(ax,den,head) in enumerate(zip(axes,[6,4],['Cross-speed: 1200 ↔ 1800 rpm','Time-step: 100 ↔ 50 µs at 1200 rpm'])):
 y=np.arange(4);v=rmat[:,j];ax.barh(y,np.ones(4)*den,color='#edf1f4',height=.56,zorder=0);ax.barh(y,v,color=gold if j==0 else teal,height=.56,zorder=2);ax.invert_yaxis();ax.set(yticks=y,yticklabels=names[:4] if j==0 else ['']*4,xlim=(0,den+.85),xticks=range(den+1));ax.set_title(head,fontsize=8.4,loc='left');ax.set_xlabel('Retained target occurrences');ax.tick_params(axis='y',length=0)
 for i,n in enumerate(v):ax.text(n+.12,i,f'{n}/{den}',va='center',fontsize=8.2,color=ink,fontweight='bold')
ax=fig.add_subplot(gs[1,:]);fig.text(.02,.53,'(b) Saarland measured bearings — all three measured axes',fontsize=10,fontweight='bold',va='top')
cm=ListedColormap(['#f2f3f4','#e2eaf0','#b7ceda','#7faabf','#237b78']);norm=BoundaryNorm(np.arange(-.5,5.5),cm.N);ax.pcolormesh(np.arange(19),np.arange(6),mat,cmap=cm,norm=norm,edgecolors='white',lw=.7,rasterized=False);ax.invert_yaxis();ax.set_xlim(0,18);ax.set_xticks(np.arange(18)+.5,[f'{a}\n{b}' for a,b in pairs]*3,fontsize=7.3);ax.set_yticks(np.arange(5)+.5,names);ax.tick_params(axis='both',length=0);ax.set_xlabel('Reciprocal nominal speed pairs (rpm)');
for j in range(18):
 for i in range(5):
  v=mat[i,j];ax.text(j+.5,i+.5,str(v),ha='center',va='center',fontsize=8,color='white' if v==4 else ink,fontweight='bold' if v==4 else 'normal');
for j,b in enumerate(bearings):ax.text(j*6+3,-.25,'B'+str(b),ha='center',va='bottom',fontsize=9,fontweight='bold',clip_on=False)
for x in [6,12]:ax.axvline(x,color='white',lw=2.1)
fig.text(.02,.025,'Cell count / 4 directed occurrences; dark cell = complete retention. No pooled accuracy.',fontsize=8,color=gray);save(fig,'rotation_transfer');qa['rotation_ross_rows']=int(rmat.size);qa['rotation_saar_cells']=int(mat.size);qa['rotation_feasible_pairs']=(mat==4).sum(axis=1).tolist();qa['rotation_joint_ceilings']=[4,12,4,2,14]
(O/'FIGURE_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
