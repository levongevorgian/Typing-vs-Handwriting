"""Rebuild all statistical tables and standalone figures. No bootstrap methods."""
from pathlib import Path
import os, json, hashlib, platform
os.environ.setdefault('MPLCONFIGDIR','/tmp/typing-handwriting-mpl')
import numpy as np
import pandas as pd
import scipy
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parents[1]
for folder in ['results','visualizations']: (P/folder).mkdir(exist_ok=True)
d=pd.read_csv(P/'data/laptop_urry.csv')
assert d.shape==(142,6) and d.pid.nunique()==142 and not d.isna().any().any()
assert set(d.condition)=={'laptop','longhand'} and d.talk.nunique()==5
assert d[['overall','factual','conceptual']].apply(lambda s:s.between(0,100).all()).all()
d['typing']=(d.condition=='laptop').astype(int)
d['gap']=d.conceptual-d.factual
G=['laptop','longhand']; L=['Typing','Handwriting']; C=['#2563a6','#b45332']
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':130,'savefig.bbox':'tight'})
figures=[]
def save(name,title,caption):
 fig=plt.gcf();fig.suptitle(title,fontsize=15,fontweight='bold');fig.tight_layout(rect=(0,0,1,.94))
 fig.savefig(P/'visualizations'/f'{name}.png', dpi=190)
 plt.close(fig);figures.append(dict(name=name,title=title,caption=caption))
def csv(name,rows):pd.DataFrame(rows).to_csv(P/'results'/f'{name}.csv',index=False)
def welch(a,b):
 a,b=np.asarray(a),np.asarray(b);u,v=a.var(ddof=1)/len(a),b.var(ddof=1)/len(b)
 se=np.sqrt(u+v);df=int(np.floor((u+v)**2/(u*u/(len(a)-1)+v*v/(len(b)-1))));diff=a.mean()-b.mean();t=diff/se;q=stats.t.ppf(.975,df)
 ref=stats.ttest_ind(a,b,equal_var=False);assert np.isclose(t,ref.statistic)
 return dict(estimate=diff,se=se,t=t,df=df,p=2*stats.t.sf(abs(t),df),lower=diff-q*se,upper=diff+q*se)
summary=[]
for outcome in ['overall','factual','conceptual','gap']:
 for g,l in zip(G,L):
  a=d.loc[d.condition==g,outcome].to_numpy();n=len(a);sd=a.std(ddof=1);q1,med,q3=np.quantile(a,[.25,.5,.75]);se=sd/np.sqrt(n)
  summary.append(dict(outcome=outcome,group=l,n=n,mean=a.mean(),median=med,sd=sd,variance=sd**2,se=se,min=a.min(),q1=q1,q3=q3,iqr=q3-q1,max=a.max(),skew=stats.skew(a,bias=False),outlier_flags=int(((a<q1-1.5*(q3-q1))|(a>q3+1.5*(q3-q1))).sum())))
csv('descriptive_statistics',summary)
audit={'rows':len(d),'unique_participants':d.pid.nunique(),'missing_cells':int(d.isna().sum().sum()),'rows_removed':0,'data_sha256':hashlib.sha256((P/'data/laptop_urry.csv').read_bytes()).hexdigest()}
(P/'results/data_audit.json').write_text(json.dumps(audit,indent=2))
counts=pd.crosstab(d.talk,d.condition).reindex(columns=G);counts.to_csv(P/'results/lecture_counts.csv')
tests=[]
for outcome in ['overall','factual','conceptual','gap']:
 tests.append(dict(outcome=outcome,**welch(*(d.loc[d.condition==g,outcome] for g in G))))
csv('welch_tests',tests)
primary=tests[0];a,b=(d.loc[d.condition==g,'overall'].to_numpy() for g in G)
def ols(X,y,names):
 X=np.asarray(X,float);y=np.asarray(y,float);beta=np.linalg.lstsq(X,y,rcond=None)[0];res=y-X@beta;df=len(y)-X.shape[1];sse=res@res;v=np.linalg.inv(X.T@X);se=np.sqrt(np.diag(v)*sse/df)
 out=pd.DataFrame(dict(term=names,estimate=beta,se=se,t=beta/se,p=2*stats.t.sf(abs(beta/se),df),lower=beta-stats.t.ppf(.975,df)*se,upper=beta+stats.t.ppf(.975,df)*se))
 return dict(X=X,beta=beta,res=res,df=df,sse=sse,table=out,r2=1-sse/np.sum((y-y.mean())**2))
y=d.overall.to_numpy();talk=pd.get_dummies(d.talk,drop_first=True,dtype=float);X=np.column_stack([np.ones(len(d)),d.typing,talk]);names=['Intercept','Typing']+list(talk.columns)
m=ols(X,y,names);simple=ols(np.column_stack([np.ones(len(d)),d.typing]),y,['Intercept','Typing'])
m['table'].to_csv(P/'results/lecture_regression.csv',index=False);simple['table'].to_csv(P/'results/simple_regression.csv',index=False)
pd.DataFrame(dict(pid=d.pid, fitted=y-m['res'], residual=m['res'])).to_csv(
    P/'results/regression_diagnostics.csv', index=False
)
# Illustrative threshold, not an official pass mark.
tab=np.array([[(x>=70).sum(),(x<70).sum()] for x in [a,b]])
chi,pchi,df_chi,expected=stats.chi2_contingency(tab,correction=False)
props=[]
for label, (above, below) in zip(L, tab):
 n=int(above+below)
 props.append(dict(group=label,n=n,at_least_70=int(above),below_70=int(below),proportion=above/n))
csv('illustrative_proportions',props)
csv('categorical_test',[dict(threshold=70,chi_square=chi,df=df_chi,chi_square_p=pchi,min_expected=expected.min())])
# Visualizations
rng=np.random.default_rng(324)
fig,axs=plt.subplots(1,3,figsize=(13,4),sharey=True)
for ax,out in zip(axs,['overall','factual','conceptual']):
 vals=[d.loc[d.condition==g,out] for g in G]
 ax.boxplot(vals,positions=[0,1],widths=.45,showfliers=False)
 for i,x in enumerate(vals):ax.scatter(i+rng.uniform(-.16,.16,len(x)),x,alpha=.45,s=17,color=C[i]);ax.scatter(i,np.mean(x),marker='D',color='black',s=35,zorder=5)
 ax.set(xticks=[0,1],xticklabels=L,title=out.title(),ylim=(-3,103));ax.grid(axis='y',alpha=.2)
axs[0].set_ylabel('Quiz score (0-100)');save('01_score_distributions','Score Distributions by Note-Taking Method','Dots: participants; boxes: middle 50%; line: median; diamond: mean. All observations retained.')
fig,axs=plt.subplots(1,2,figsize=(10,4),sharex=True,sharey=True)
for ax,x,l,c in zip(axs,[a,b],L,C):ax.hist(x,bins=np.arange(0,101,10),color=c,edgecolor='white');ax.set(title=l,xlabel='Overall score',ylabel='Participants')
save('02_histograms','Overall Score Distributions','Identical bins and axes; the last bin includes 100.')
fig,axs=plt.subplots(1,2,figsize=(10,4))
for ax,x,l in zip(axs,[a,b],L):stats.probplot(x,dist='norm',plot=ax);ax.set(title=l,xlabel='Theoretical normal quantile',ylabel='Observed score')
save('03_normal_probability','Normal Probability Plots of Overall Scores','Look for departures from the straight reference line, especially in the tails.')
fig,ax=plt.subplots(figsize=(9,4))
contrasts=[('Overall (primary)',tests[0]),('Factual (secondary)',tests[1]),('Conceptual (secondary)',tests[2]),('Question-type gap',tests[3])]
for i,(label,r) in enumerate(contrasts):ax.errorbar(r['estimate'],i,xerr=[[r['estimate']-r['lower']],[r['upper']-r['estimate']]],fmt='o',capsize=4,color=C[0])
ax.axvline(0,color='gray',ls='--');ax.set(yticks=range(4),yticklabels=[x[0] for x in contrasts],xlabel='Typing minus handwriting (points), marginal 95% CI');ax.invert_yaxis()
save('04_mean_difference_intervals','Mean Differences and 95% Confidence Intervals','Intervals are individual 95% intervals. Secondary comparisons are exploratory.')
fig,ax=plt.subplots(figsize=(9,4));xx=np.linspace(-4,4,500);ax.plot(xx,stats.t.pdf(xx,primary['df']),color=C[0]);tail=abs(primary['t']);ax.fill_between(xx,stats.t.pdf(xx,primary['df']),where=abs(xx)>=tail,color=C[1],alpha=.4);ax.axvline(primary['t'],color=C[0],ls='--');ax.set(xlabel='t statistic under equal population means',ylabel='Density')
save('05_hypothesis_test','Welch Two-Sample t-Test for Overall Scores','Shading represents both tails at least as far from zero as the observed statistic. The p-value is not the probability that the null is true.')
fig,ax=plt.subplots(figsize=(8,4))
for i,g in enumerate(G):
 z=d[d.condition==g];means=[z.factual.mean(),z.conceptual.mean()];ax.plot([0,1],means,'o-',color=C[i],label=L[i])
ax.set(xticks=[0,1],xticklabels=['Factual','Conceptual'],ylabel='Mean score',ylim=(50,85));ax.legend();save('06_question_type','Mean Scores by Question Type and Note-Taking Method','Lines summarize means, not individual change over time. The formal comparison uses conceptual minus factual within each participant.')
fig,ax=plt.subplots(figsize=(10,4))
for i,g in enumerate(G):
 z=d[d.condition==g].groupby('talk').overall.agg(['mean','count','std']).reindex(counts.index);ax.errorbar(np.arange(5)+(-.1 if i==0 else .1),z['mean'],yerr=stats.t.ppf(.975,z['count']-1)*z['std']/np.sqrt(z['count']),fmt='o',capsize=3,label=L[i],color=C[i])
ax.set(xticks=range(5),xticklabels=counts.index,ylabel='Mean overall score; 95% CI');ax.legend();save('07_lecture_means','Mean Overall Scores by Lecture and Note-Taking Method','Small subgroups have wide intervals. These are descriptive means with marginal t intervals, not five independent confirmatory tests.')
fig,ax=plt.subplots(figsize=(8,3.5))
adj=m['table'].iloc[1]
for i,(name,est,lo,hi) in enumerate([('Unadjusted Welch',primary['estimate'],primary['lower'],primary['upper']),('Adjusted for lecture',adj.estimate,adj.lower,adj.upper)]):ax.errorbar(est,i,xerr=[[est-lo],[hi-est]],fmt='o',capsize=5,color=C[i])
ax.set(yticks=[0,1],yticklabels=['Unadjusted Welch','Adjusted for lecture'],xlabel='Typing minus handwriting (points), 95% CI');ax.axvline(0,color='gray',ls='--');save('08_adjusted_comparison','Unadjusted and Lecture-Adjusted Mean Differences','Adjusted result uses an additive model with lecture indicators and a common typing effect; the 95% interval uses the usual regression t distribution.')
fig,axs=plt.subplots(1,2,figsize=(10,4))
axs[0].scatter(y-m['res'],m['res'],alpha=.6)
axs[0].axhline(0,color='gray')
axs[0].set(xlabel='Fitted overall score',ylabel='Residual')
stats.probplot(m['res'],plot=axs[1])
axs[1].set(title='Residual normal probability')
save('09_regression_diagnostics','Lecture-Adjusted Regression Diagnostics','Use the residual plot to inspect spread and the normal probability plot to inspect departures from normality.')
fig,ax=plt.subplots(figsize=(8,4))
for g,l,c in zip(G,L,C):
 z=d[d.condition==g];ax.scatter(z.factual,z.conceptual,label=l,color=c,alpha=.65)
ax.set(xlabel='Factual score',ylabel='Conceptual score',xlim=(-2,102),ylim=(-2,102));ax.legend();save('10_factual_conceptual','Association Between Factual and Conceptual Scores','Each point pairs one participant’s factual and conceptual scores.')
fig,ax=plt.subplots(figsize=(7,4))
ax.bar(L,[r['proportion'] for r in props],color=C,width=.55)
ax.set(ylabel='Proportion scoring at least 70',ylim=(0,1))
save('11_illustrative_threshold','Proportions of Participants Scoring at Least 70','The 70-point cutoff is illustrative.')
results=dict(primary=primary,adjusted=adj.to_dict(),r_squared=m['r2'],tests=tests,proportions=props,categorical_p=pchi,figures=figures,audit=audit,versions=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,matplotlib=matplotlib.__version__))
(P/'results/analysis.json').write_text(json.dumps(results,indent=2,default=lambda x:x.item()))
print(json.dumps({k:results[k] for k in ['primary','adjusted','categorical_p']},indent=2))
