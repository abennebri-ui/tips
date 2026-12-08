import pandas as pd, numpy as np
from scipy.stats import poisson
s=pd.read_pickle('data_fbref/summary.pkl'); s=s[s.ok&(s.pg!='GK')]
m=pd.read_pickle('data_fbref/misc.pkl'); m=m[m.ok&(m.pg!='GK')&(m.season>=2023)]
print('per-90 rates: starters vs substitutes (Big-5; shots/SoT/tackles 2024/25-, fouls 2023-)')
for d,stats in [(s,['Sh','SoT','Tkl']),(m,['Fls','Fld','CrdY'])]:
    for pg in ['ST','W','AM','CM','FB','CB']:
        x=d[d.pg==pg]; a=x[x.start]; b=x[~x.start]
        print(' ',pg,{st:(round(a[st].sum()/a.Min.sum()*90,3),round(b[st].sum()/b.Min.sum()*90,3),round((b[st].sum()/b.Min.sum())/(a[st].sum()/a.Min.sum()),2)) for st in stats})
print('starters: per-90 rate by minutes played band (is count linear in minutes?)')
x=s[s.start]; x=x.assign(b=pd.cut(x.Min,[0,45,60,75,89,90]))
print(x.groupby('b',observed=True).apply(lambda z: pd.Series({'n':len(z),'Sh90':z.Sh.sum()/z.Min.sum()*90,'Tkl90':z.Tkl.sum()/z.Min.sum()*90})).round(3).to_string())
x=m[m.start]; x=x.assign(b=pd.cut(x.Min,[0,45,60,75,89,90]))
print(x.groupby('b',observed=True).apply(lambda z: pd.Series({'n':len(z),'Fls90':z.Fls.sum()/z.Min.sum()*90,'Fld90':z.Fld.sum()/z.Min.sum()*90,'yc90':z.CrdY.sum()/z.Min.sum()*90})).round(3).to_string())
# Jensen illustration with the empirical 5-sub-era minutes distributions
ms=m[m.start]
print('Jensen: P(X>=k) using mean minutes vs full empirical minutes distribution (Poisson, starter, by position), rate per 90 on pitch')
for pg,r in [('ST',3.0),('ST',2.0),('W',2.0),('CM',1.0),('CB',0.5),('CM',2.0)]:
    fr=ms[ms.pg==pg].Min.values/90
    for k in [1,2]:
        a=poisson.sf(k-1,r*fr.mean()); b=poisson.sf(k-1,r*fr).mean()
        print(f'  {pg} rate {r}/90 P({k}+): mean-minutes {a:.4f} vs mixture {b:.4f}  diff {a-b:+.4f}  fair odds {1/a:.3f} vs {1/b:.3f}')
# individual minutes heterogeneity: sd across player-seasons of mean minutes when starting (>=10 starts)
g=ms.assign(key=ms.pid+ms.season.astype(str)).groupby(['pg','key']).Min.agg(['mean','size']); g=g[g['size']>=10]
print('between-player sd of mean starter minutes by position (>=10 starts):',g.groupby('pg')['mean'].std().round(1).to_dict(),' 10th-90th pct:',{pg:(round(v.quantile(.1),1),round(v.quantile(.9),1)) for pg,v in g.groupby('pg')['mean']})
