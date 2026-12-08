import pandas as pd, numpy as np, warnings
import statsmodels.api as sm
warnings.filterwarnings('ignore')
m=pd.read_pickle('data_fbref/misc.pkl'); s=m[m.ok&(m.season>=2018)&(m.season<=2024)].copy()
s['date']=pd.to_datetime(s.Match_Date); s['opp']=np.where(s.Home_Away=='Home',s.Away_Team,s.Home_Team); s['home']=(s.Home_Away=='Home').astype(int)
s['key']=s.pid+'_'+s.season.astype(str)+'_'+s.Team
def pdev(y,mu): mu=np.clip(mu,1e-6,None); return 2*np.mean(np.where(y>0,y*np.log(y/mu),0)-(y-mu))
for stat,K in [('Fls',8),('Fld',5),('TklW',10)]:
    d=s.copy(); d['y']=d[stat]
    t=d.groupby(['lg','season','mid','Team','opp','home','date']).agg(T=('y','sum')).reset_index().sort_values('date')
    t['lgm']=t.groupby(['lg','season'])['T'].transform('mean')
    g=t.groupby(['season','opp']); t['n_ag']=g.cumcount(); t['ag_prior']=(g['T'].cumsum()-t['T'])/t['n_ag'].replace(0,np.nan)
    t['f_opp']=(1+(t.n_ag/(t.n_ag+10))*(t.ag_prior/t.lgm-1)).fillna(1)
    hm=t.groupby('home')['T'].mean(); t['f_home']=t.home.map(hm)/t['T'].mean()
    d=d.merge(t[['mid','Team','f_opp','f_home','n_ag']],on=['mid','Team']).sort_values(['date','mid']).reset_index(drop=True)
    st=d[d.start&(d.pg!='GK')].copy()
    pri=st.groupby('pg').apply(lambda x: x.y.sum()/x.Min.sum()*90); mfr=st.groupby('pg').Min.mean()/90
    g=st.groupby('key'); st['cy']=g.y.cumsum()-st.y; st['cm']=g.Min.cumsum()-st.Min; st['napp']=g.cumcount()
    st['r_hat']=(st.cy+K*st.pg.map(pri))/(st.cm/90+K); st['m_hat']=((st.cm+3*st.pg.map(mfr)*90)/(st.napp+3))/90
    st['loo']=(g.y.transform('sum')-st.y+K*st.pg.map(pri))/((g.Min.transform('sum')-st.Min)/90+K); st['exp']=st.loo*st.Min/90
    e=st[(st.napp>=5)&(st.n_ag>=5)].copy()
    X=sm.add_constant(np.column_stack([np.log(e.f_opp),e.home])); f=sm.GLM(e.y,X,family=sm.families.Poisson(),offset=np.log(np.clip(e.r_hat*e.m_hat,1e-6,None))).fit()
    print(f'\n==== {stat}: N={len(e)} deviance position-mean {pdev(e.y,e.pg.map(pri)*e.m_hat):.4f} | own rate {pdev(e.y,e.r_hat*e.m_hat):.4f} | x team opp factor x home {pdev(e.y,e.r_hat*e.m_hat*e.f_opp*e.f_home):.4f} | actual minutes {pdev(e.y,e.r_hat*e.Min/90*e.f_opp*e.f_home):.4f}; GLM coef log(team opp factor) {np.asarray(f.params)[1]:.3f} [{np.asarray(f.bse)[1]:.3f}] home {np.asarray(f.params)[2]:.3f} [{np.asarray(f.bse)[2]:.3f}]')
    for vm in [False,True]:
        a=st.groupby(['opp','mid','date','pg','home','season']).agg(A=('y','sum'),E=('exp','sum'),n=('y','size')).reset_index().sort_values('date')
        keys=['season','opp','pg']+(['home'] if vm else [])
        g=a.groupby(keys)
        for c in ['A','E','n']: a['r'+c]=g[c].transform(lambda x: x.shift(1).rolling(8,min_periods=3).sum())
        a['pf']=a.rA/a.rE
        e2=e.merge(a[['opp','mid','pg','pf','rn']],on=['opp','mid','pg'],how='left').dropna(subset=['pf']); e2=e2[e2.pf>0]
        base=e2.r_hat*e2.f_opp*e2.f_home*e2.m_hat; w=e2.rn/(e2.rn+20); fm=(1+w*(e2.pf/e2.f_opp-1)).clip(0.85,1.15)
        lp=np.log(e2.pf.clip(0.2,5)); f=sm.GLM(e2.y,sm.add_constant(lp),family=sm.families.Poisson(),offset=np.log(np.clip(base,1e-6,None))).fit()
        f0=sm.GLM(e2.y,sm.add_constant(lp),family=sm.families.Poisson(),offset=np.log(np.clip(e2.r_hat*e2.f_home*e2.m_hat,1e-6,None))).fit()
        # optimal-weight version: base * pf^b
        b=np.asarray(f.params)[1]
        print(f'   pos-vs-opp ({"same venue" if vm else "all venues"}, last 8, this season) N={len(e2)} median player-games={e2.rn.median():.0f} sd(log factor)={lp.std():.3f} | deviance base {pdev(e2.y,base):.4f} -> with method factor {pdev(e2.y,base*fm):.4f} | coef given team factor {b:.3f} [{np.asarray(f.bse)[1]:.3f}] ; without team factor {np.asarray(f0.params)[1]:.3f} [{np.asarray(f0.bse)[1]:.3f}] ; deviance with fitted weight {pdev(e2.y,f.fittedvalues):.4f}')
