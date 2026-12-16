"""Independent statistical and artifact checks, using committed or rebuilt results."""
from pathlib import Path
import hashlib,json,csv,re
import numpy as np
import pandas as pd
from scipy import stats
P=Path(__file__).resolve().parents[1]
r=json.loads((P/'results/analysis.json').read_text());d=pd.read_csv(P/'data/laptop_urry.csv');a=d.loc[d.condition=='laptop','overall'];b=d.loc[d.condition=='longhand','overall']
assert d.shape==(142,6) and d.pid.nunique()==142 and not d.isna().any().any()
assert hashlib.sha256((P/'data/laptop_urry.csv').read_bytes()).hexdigest()==r['audit']['data_sha256']
ref=stats.ttest_ind(a,b,equal_var=False)
df=int(np.floor(ref.df))
p_value=2*stats.t.sf(abs(ref.statistic),df)
half=stats.t.ppf(.975,df)*r['primary']['se']
assert r['primary']['df']==df
assert np.allclose([ref.statistic,p_value,r['primary']['estimate']-half,r['primary']['estimate']+half],
                   [r['primary'][x] for x in ['t','p','lower','upper']])
assert np.isclose(r['primary']['estimate'],1.9917396322333332)
# A separate within-lecture centering calculation verifies the adjusted condition coefficient.
g=(d.condition=='laptop').astype(float);gc=g-g.groupby(d.talk).transform('mean');yc=d.overall-d.groupby('talk').overall.transform('mean');coef=(gc@yc)/(gc@gc)
assert np.isclose(coef,r['adjusted']['estimate'])
assert np.allclose([r['adjusted']['lower'], r['adjusted']['upper'], r['adjusted']['p']], [-3.372699513896081, 6.679568781060007, 0.5164325052223383])
for z in r['tests']:
 assert z['lower']<z['estimate']<z['upper'] and ((z['lower']<=0<=z['upper'])==(z['p']>=.05))
assert len(r['figures'])==11
for z in r['figures']:
 assert (P / 'visualizations' / f'{z["name"]}.png').stat().st_size > 1000
for rel in ['README.md', 'docs/methods.md', 'docs/course_mapping.md']:
    assert (P / rel).stat().st_size > 100

with (P / 'report.pdf').open('rb') as report:
    assert report.read(5) == b'%PDF-'

generated_html = P / 'reports' / 'analysis_report.html'
if generated_html.is_file():
    for target in re.findall(r'(?:src|href)="([^"]+)"', generated_html.read_text()):
        if not target.startswith(('http', '#')):
            assert (generated_html.parent / target).exists(), target

print('PASS: data integrity, Welch inference, adjusted estimate, secondary tests, 11 PNG figures, and final report.')
