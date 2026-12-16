#!/usr/bin/env python3
"""Render retrospective ray-score figure from exact audit CSV files."""
import csv,sys
from pathlib import Path
from fractions import Fraction as F
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
folder=Path(sys.argv[1]);out=Path(sys.argv[2]);rows={(x['scope'],x['bearing']):x for x in csv.DictReader((folder/'radial_folds.csv').open())};records=list(csv.DictReader((folder/'radial_records.csv').open()))
settings=[('new_only','K004','K004: either scope'),('new_only','K005','K005: additional only'),('prior_panel_plus_new','K005','K005: earlier + additional'),('new_only','KA15','KA15: additional only'),('prior_panel_plus_new','KA15','KA15: earlier + additional')]
fig,axes=plt.subplots(5,1,figsize=(7.1,4.6),sharex=True)
for ax,(s,b,label) in zip(axes,settings):
 row=rows[s,b];g=float(F(row['gamma']));alpha=float(F(row['margin_multiplier']));q=sorted(float(F(r['q'])) for r in records if r['scope']==s and r['bearing']==b)
 ax.axvspan(1,g,color='#dcece6',alpha=1,zorder=0);ax.axvline(g,color='#3b4652',lw=1.2,zorder=2);ax.axvline(alpha,color='#aa591f',lw=1.4,ls='--',zorder=3)
 offsets=[-.19,-.09,.01,.11,.21];ax.scatter(q,[offsets[i%len(offsets)] for i in range(len(q))],s=13,marker='o' if b.startswith('K00') else 'x',color='#24567e' if b.startswith('K00') else '#8f293e',linewidths=.9,zorder=4)
 ax.set_xlim(.99,1.56);ax.set_ylim(-.32,.32);ax.set_yticks([]);ax.text(-.025,.5,label.replace(': ',':\n'),transform=ax.transAxes,va='center',ha='right',fontsize=8,fontweight='semibold');ax.spines[['top','left','right']].set_visible(False);ax.grid(axis='x',alpha=.16);ax.tick_params(axis='x',labelsize=8)
axes[-1].set_xlabel('Required multiplier $q_p(t)$ (dimensionless)',fontsize=9)
fig.legend(handles=[Patch(facecolor='#dcece6',label='Development-safe interval'),Line2D([],[],color='#aa591f',ls='--',label='Maximum-margin multiplier'),Line2D([],[],color='#3b4652',label='Strict exclusion boundary'),Line2D([],[],marker='o',ls='',color='#24567e',label='Healthy'),Line2D([],[],marker='x',ls='',color='#8f293e',label='Damaged')],loc='lower center',ncol=3,frameon=False,fontsize=8,bbox_to_anchor=(.5,-.005))
fig.subplots_adjust(left=.23,right=.985,top=.97,bottom=.18,hspace=.32)
fig.savefig(out,bbox_inches='tight',metadata={'Creator':'H5 reproducibility script','CreationDate':None,'ModDate':None})
