import pandas as pd, numpy as np
pd.set_option('display.width',250); pd.set_option('display.float_format',lambda x:f'{x:.3f}')
m=pd.read_pickle('data_fbref/misc.pkl'); s=pd.read_pickle('data_fbref/summary.pkl')
m=m[m.ok]; s=s[s.ok]
print('== sanity: starter minutes / sub minutes'); print(m.groupby('start')['Min'].describe().to_string())
# ---------- M1 minutes
st=m[m.start & (m.pg!='GK')].copy()
def era(r):
    if r.season in (2018,2019): return 'A_3subs_2018-19'
    if r.season==2020: return 'B_2020_mixed'
    if r.lg=='ENG' and r.season in (2021,2022): return 'C_ENG_3subs_2021-22'
    if r.season in (2021,2022): return 'D_others_5subs_2021-22'
    return 'E_5subs_2023-26'
st['era']=[ 'A_3subs_2018-19' if se in (2018,2019) else 'B_2020_mixed' if se==2020 else ('C_ENG_3subs_2021-22' if lg=='ENG' else 'D_others_5subs_2021-22') if se in (2021,2022) else 'E_5subs_2023-26' for se,lg in zip(st.season,st.lg)]
st['full']=(st.Min>=90)
print('\n== M1 starters (outfield): mean minutes, P(full 90), by era')
print(st.groupby('era').agg(n=('Min','size'),mean_min=('Min','mean'),p_full=('full','mean'),p_le60=('Min',lambda x:(x<=60).mean()),p_le45=('Min',lambda x:(x<=45).mean())).to_string())
e5=st[st.era=='E_5subs_2023-26']
print('\n== M1 5-sub era by position: mean, P(full), quantiles of exit minute given subbed')
def q(x,p): return x.quantile(p)
g=e5.groupby('pg'); 
out=g.agg(n=('Min','size'),mean_min=('Min','mean'),p_full=('full','mean'),p_le45=('Min',lambda x:(x<=45).mean()),p_le60=('Min',lambda x:(x<=60).mean()),p_le70=('Min',lambda x:(x<=70).mean()),p_le80=('Min',lambda x:(x<=80).mean()))
sub=e5[~e5.full].groupby('pg')['Min'].quantile([.1,.25,.5,.75,.9]).unstack()
print(out.join(sub).to_string())
a3=st[st.era=='A_3subs_2018-19'].groupby('pg').agg(mean_min3=('Min','mean'),p_full3=('full','mean'))
print(a3.to_string())
print('\n== M1 yellow-carded vs not (5-sub era): P(full 90), mean min')
e5c=e5.assign(yc=(e5.CrdY>=1)&(e5.CrdR==0))
print(e5c[e5c.CrdR==0].groupby(['pg','yc']).agg(n=('Min','size'),p_full=('full','mean'),mean_min=('Min','mean')).unstack().to_string())
# ---------- dispersion
def disp(df,stat,minstarts=10,label=''):
    d=df[df.start&(df.pg!='GK')].copy(); d['key']=d.pid+'_'+d.season.astype(str)+'_'+d.Team
    g=d.groupby('key'); d['n']=g[stat].transform('size'); d=d[d.n>=minstarts]
    g=d.groupby('key'); tot=g[stat].transform('sum'); tm=g['Min'].transform('sum'); d=d[tot>0]
    g=d.groupby('key'); d['mu']=g[stat].transform('sum')/g['Min'].transform('sum')*d.Min
    d['mu_pg']=g[stat].transform('mean')   # per-start mean ignoring minutes
    nk=d.key.nunique(); N=len(d); df_=N-nk
    d=d[d.mu>0]
    phi=((d[stat]-d.mu)**2/d.mu).sum()/df_; phi2=((d[stat]-d.mu_pg)**2/d.mu_pg).sum()/df_
    f=d[d.Min>=90]; phif=((f[stat]-f.mu)**2/f.mu).sum()/(len(f)-f.key.nunique())
    res={'stat':label or stat,'N':N,'player_seasons':nk,'mean_per_start':d[stat].mean(),'phi_minutes_adj':phi,'phi_per_start(no minutes)':phi2,'phi_full90_only':phif}
    # by mean band
    d['band']=pd.cut(d.mu_pg,[0,0.5,1,1.5,2.5,10])
    b=d.groupby('band',observed=True).apply(lambda x: pd.Series({'N':len(x),'phi':((x[stat]-x.mu)**2/x.mu).sum()/(len(x)*df_/N),'phi_ps':((x[stat]-x.mu_pg)**2/x.mu_pg).sum()/(len(x)*df_/N),'p0_obs':(x[stat]==0).mean(),'p0_pois':np.exp(-x.mu).mean()}))
    # by position
    bp=d.groupby('pg').apply(lambda x: pd.Series({'N':len(x),'mean':x[stat].mean(),'phi':((x[stat]-x.mu)**2/x.mu).sum()/(len(x)*df_/N),'phi_ps':((x[stat]-x.mu_pg)**2/x.mu_pg).sum()/(len(x)*df_/N)}))
    return res,b,bp
print('\n== M2/S1 dispersion (Pearson var/mean vs player-season rate x minutes; starters, >=10 starts)')
rows=[]
for df,stat in [(s,'Sh'),(s,'SoT'),(s,'Tkl'),(m,'Fls'),(m,'Fld'),(m,'TklW'),(m,'Crs'),(m,'CrdY')]:
    r,b,bp=disp(df,stat); rows.append(r)
    print('\n--',stat,'by mean band'); print(b.to_string()); print(bp.to_string())
print(pd.DataFrame(rows).to_string())
r,b,bp=disp(s,'Sh',minstarts=6); print('Sh minstarts 6',r)
# ---------- k by method of moments
phis={r['stat']:r['phi_minutes_adj'] for r in rows}
def kmom(df,stat,phi,mine=3):
    d=df[df.start&(df.pg!='GK')].copy(); d['key']=d.pid+'_'+d.season.astype(str)+'_'+d.Team
    a=d.groupby(['key','pg','lg','season']).agg(y=(stat,'sum'),e=('Min',lambda x:x.sum()/90)).reset_index()
    # modal pg per key
    a=a.sort_values('e',ascending=False).drop_duplicates('key'); a=a[a.e>=mine]
    out=[]
    for pg,x in list(a.groupby('pg'))+[('ALL(raw, no position prior)',a)]:
        mm=x.y.sum()/x.e.sum(); r=x.y/x.e; S=(x.e*(r-mm)**2).sum(); n=len(x)
        tau2=(S-(n-1)*phi*mm)/(x.e.sum()-(x.e**2).sum()/x.e.sum())
        out.append({'pg':pg,'n_ps':n,'rate90':mm,'sd_true':np.sqrt(max(tau2,0)),'cv_true':np.sqrt(max(tau2,0))/mm,'k_90s(phi)':phi*mm/tau2 if tau2>0 else np.inf,'k_90s(poisson)':mm/((S-(n-1)*mm)/(x.e.sum()-(x.e**2).sum()/x.e.sum()))})
    return pd.DataFrame(out)
print('\n== M3/S2 shrinkage constant k (90s of starts at which weight on own rate = 0.5), prior = league position-group mean')
for df,stat in [(s,'Sh'),(s,'SoT'),(s,'Tkl'),(m,'Fls'),(m,'Fld'),(m,'TklW'),(m,'CrdY')]:
    print('\n--',stat,'phi',round(phis[stat],3)); print(kmom(df,stat,phis[stat]).to_string())
# on-target share: beta-binomial MoM
d=s[s.start&(s.pg!='GK')].copy(); d['key']=d.pid+'_'+d.season.astype(str)
a=d.groupby(['key']).agg(sh=('Sh','sum'),sot=('SoT','sum'),pg=('pg',lambda x:x.mode().iat[0])).reset_index(); a=a[a.sh>=10]
print('\n== on-target share: between-player true SD and k (shots) by position')
for pg,x in list(a.groupby('pg'))+[('ALL',a)]:
    p=x.sot.sum()/x.sh.sum(); r=x.sot/x.sh; S=(x.sh*(r-p)**2).sum(); n=len(x)
    tau2=(S-(n-1)*p*(1-p))/(x.sh.sum()-(x.sh**2).sum()/x.sh.sum())
    print(pg,n,'p=%.3f'%p,'sd_true=%.3f'%np.sqrt(max(tau2,0)),'k_shots=%.0f'%((p*(1-p)-tau2)/tau2 if tau2>0 else np.inf))
# SoT | shots binomial dispersion at match level
d2=d[d.Sh>0].merge(a[['key','sh','sot']],on='key'); d2['p']=(d2.sot-d2.SoT+0.33*8)/(d2.sh-d2.Sh+8)
d2=d2[(d2.p>0)&(d2.p<1)]
print('SoT|shots binomial Pearson phi (LOO-shrunk share):', (((d2.SoT-d2.Sh*d2.p)**2/(d2.Sh*d2.p*(1-d2.p))).mean()).round(3), 'n',len(d2))
# ---------- M4 cards
print('\n== M4 yellow cards per 90 by position (starters, 2023-26) and P(yellow | fouls in match)')
x=m[m.start&(m.season>=2023)&(m.pg!='GK')]
print(x.groupby('pg').apply(lambda d: pd.Series({'yc90':d.CrdY.sum()/d.Min.sum()*90,'fouls90':d.Fls.sum()/d.Min.sum()*90,'yc_per_foul':d.CrdY.sum()/d.Fls.sum(),'P(yc) per start':(d.CrdY>=1).mean()})).to_string())
x=x.assign(fb=x.Fls.clip(upper=5)); print(x.groupby('fb').agg(n=('CrdY','size'),p_yc=('CrdY',lambda v:(v>=1).mean())).T.to_string())
# split-half: which first-half stat predicts second-half cards/90?
d=m[m.start&(m.pg!='GK')].copy(); d['key']=d.pid+'_'+d.season.astype(str); d['n']=d.groupby('key').cumcount(); d['N']=d.groupby('key')['Min'].transform('size')
d=d[(d.N>=20)]; d['half']=d.n%2
h=d.groupby(['key','half']).agg(yc=('CrdY','sum'),f=('Fls','sum'),fd=('Fld','sum'),mn=('Min','sum'),pg=('pg',lambda x:x.mode().iat[0])).reset_index()
for c in ['yc','f','fd']: h[c+'90']=h[c]/h.mn*90
w=h.pivot(index='key',columns='half',values=['yc90','f90','fd90']); pgk=h.drop_duplicates('key').set_index('key').pg
w.columns=[f'{a}_{b}' for a,b in w.columns]; w['pg']=pgk
wd=w.copy(); 
for c in w.columns[:-1]: wd[c]=w[c]-w.groupby('pg')[c].transform('mean')
print('\nsplit-half (odd/even starts, player-seasons >=20 starts, n=%d; mean half size %.1f starts): correlations raw / within-position'%(len(w),d.groupby('key').size().mean()/2))
for a,b in [('yc90_0','yc90_1'),('f90_0','yc90_1'),('f90_0','f90_1'),('fd90_0','fd90_1')]:
    print(a,b,'raw %.3f within-pos %.3f'%(w[a].corr(w[b]),wd[a].corr(wd[b])))
