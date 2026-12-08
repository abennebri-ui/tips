import pandas as pd, numpy as np, warnings
from scipy.stats import poisson, nbinom
import statsmodels.api as sm
warnings.filterwarnings('ignore')
pd.set_option('display.width',250); pd.set_option('display.float_format',lambda x:f'{x:.4f}')
s=pd.read_pickle('data_fbref/summary.pkl'); s=s[s.ok].copy()
s['date']=pd.to_datetime(s.Match_Date); s['opp']=np.where(s.Home_Away=='Home',s.Away_Team,s.Home_Team); s['home']=(s.Home_Away=='Home').astype(int)
s['key']=s.pid+'_'+s.season.astype(str)+'_'+s.Team
def pdev(y,mu): 
    mu=np.clip(mu,1e-6,None); return 2*np.mean(np.where(y>0,y*np.log(y/mu),0)-(y-mu))
def run(stat,K):
    d=s.copy(); d['y']=d[stat]
    # team totals
    t=d.groupby(['lg','season','mid','Team','opp','home','date']).agg(T=('y','sum')).reset_index().sort_values('date')
    lgm=t.groupby(['lg','season'])['T'].transform('mean'); t['lgm']=lgm
    g=t.groupby(['season','Team']); t['n_for']=g.cumcount(); t['for_prior']=(g['T'].cumsum()-t['T'])/t['n_for'].replace(0,np.nan)
    g=t.groupby(['season','opp']); t['n_ag']=g.cumcount(); t['ag_prior']=(g['T'].cumsum()-t['T'])/t['n_ag'].replace(0,np.nan)
    sh=lambda r,n,k=10: 1+(n/(n+k))*(r-1)
    t['f_for']=sh(t.for_prior/t.lgm,t.n_for).fillna(1); t['f_opp']=sh(t.ag_prior/t.lgm,t.n_ag).fillna(1)
    hm=t.groupby('home')['T'].mean(); t['f_home']=t.home.map(hm)/t['T'].mean()
    t['That']=t.lgm*t.f_for; t['That_opp']=t.lgm*t.f_for*t.f_opp*t.f_home
    d=d.merge(t[['mid','Team','T','lgm','That','That_opp','f_opp','f_home','n_for','n_ag']],on=['mid','Team'])
    d=d.sort_values(['date','mid']).reset_index(drop=True)
    g=d.groupby('key'); d['cy']=g['y'].cumsum()-d['y']; d['cm']=g['Min'].cumsum()-d['Min']; d['napp']=g.cumcount()
    d['cT']=(d['T']*d['Min']/90); d['cTc']=d.groupby('key')['cT'].cumsum()-d['cT']   # team shots while on pitch (approx)
    d['cst']=d.groupby('key')['start'].cumsum()-d['start']
    d['mst']=np.where(d.start,d.Min,0); d['cmst']=d.groupby('key')['mst'].cumsum()-d['mst']
    pri=d[d.start].groupby('pg').apply(lambda x: pd.Series({'r90':x.y.sum()/x.Min.sum()*90,'share':x.y.sum()/x.cT.sum(),'mfrac':x.Min.mean()/90}))
    d=d.join(pri,on='pg')
    d['r_hat']=(d.cy+K*d.r90)/(d.cm/90+K)
    d['share_hat']=(d.cy+K*d.lgm*d.share)/(d.cTc+K*d.lgm)
    d['m_hat']=((d.cmst+3*d.mfrac*90)/(d.cst+3))/90
    e=d[d.start&(d.pg!='GK')&(d.napp>=5)&(d.n_for>=5)&(d.n_ag>=5)&(d.season==2025)].copy()
    mf=e.Min/90
    res={'N':len(e),'mean':e.y.mean()}
    res['0 position mean x m_hat']=pdev(e.y,e.r90*e.m_hat)
    res['A rate x m_hat']=pdev(e.y,e.r_hat*e.m_hat)
    res['B share x That x m_hat']=pdev(e.y,e.share_hat*e.That*e.m_hat)
    res['C rate x opp x home x m_hat']=pdev(e.y,e.r_hat*e.f_opp*e.f_home*e.m_hat)
    res['D share x That_opp x m_hat']=pdev(e.y,e.share_hat*e.That_opp*e.m_hat)
    res['A* rate x actual minutes']=pdev(e.y,e.r_hat*mf)
    res['C* rate x opp x home x actual minutes']=pdev(e.y,e.r_hat*e.f_opp*e.f_home*mf)
    res['D* share x ACTUAL team total x actual minutes']=pdev(e.y,e.share_hat*e['T']*mf)
    res['D+ share x ACTUAL team total x m_hat']=pdev(e.y,e.share_hat*e['T']*e.m_hat)
    # GLM: do opp/home factors carry full weight?
    X=sm.add_constant(np.column_stack([np.log(e.f_opp),e.home]))
    fit=sm.GLM(e.y,X,family=sm.families.Poisson(),offset=np.log(np.clip(e.r_hat*e.m_hat,1e-6,None))).fit()
    res['glm coef log(f_opp) [se]']='%.3f [%.3f]'%(np.asarray(fit.params)[1],np.asarray(fit.bse)[1]); res['glm coef home [se]']='%.3f [%.3f]'%(np.asarray(fit.params)[2],np.asarray(fit.bse)[2])
    X=sm.add_constant(np.column_stack([np.log(np.clip(e['T'],0.5,None)/np.clip(e.That,0.5,None))]))
    fit=sm.GLM(e.y,X,family=sm.families.Poisson(),offset=np.log(np.clip(e.r_hat*mf,1e-6,None))).fit()
    res['glm elasticity of player count to team-total surprise log(T/That) [se]']='%.3f [%.3f]'%(np.asarray(fit.params)[1],np.asarray(fit.bse)[1])
    return d,e,t,res
out={}
for stat,K in [('Sh',5),('SoT',10),('Tkl',8)]:
    d,e,t,res=run(stat,K); out[stat]=(d,e,t)
    print('\n==== S3',stat,'K=',K,'  mean Poisson deviance per player-start (lower better), 2024/25 Big-5, rolling within-season priors')
    for k,v in res.items(): print('  %-75s %s'%(k,v if isinstance(v,str) else round(v,4)))
# K sensitivity for shots (rate model)
print('\n== K sensitivity (rate x m_hat deviance):')
for stat,Ks in [('Sh',[0.5,2,3,5,8,10,15,25]),('SoT',[2,5,10,15,25,40]),('Tkl',[2,5,8,12,25])]:
    r=[]
    for K in Ks:
        d,e,t,res=run(stat,K); r.append((K,round(res['A rate x m_hat'],4)))
    print(stat,r)
# ---------- position-vs-opponent factor (step 7 analogue), shots & tackles
for stat,K in [('Sh',5),('Tkl',8)]:
    d,e,t=out[stat]
    # LOO season rate for 'baseline' of slot players (generous: uses full season)
    g=d.groupby('key'); d['loo']=(g['y'].transform('sum')-d.y+K*d.r90)/((g['Min'].transform('sum')-d.Min)/90+K)
    st=d[d.start&(d.pg!='GK')].copy(); st['exp']=st.loo*st.Min/90
    for venue_match in [False,True]:
        a=st.groupby(['opp','mid','date','pg','home']).agg(A=('y','sum'),E=('exp','sum'),n=('y','size')).reset_index().sort_values('date')
        # 'opp' is the defending team; home flag is attacker's venue
        keys=['opp','pg']+(['home'] if venue_match else [])
        g=a.groupby(keys)
        for c in ['A','E','n']: a['r'+c]=g[c].transform(lambda x: x.shift(1).rolling(8,min_periods=3).sum())
        a['pf']=a.rA/a.rE
        e2=e.merge(a[['opp','mid','pg','pf','rn']],on=['opp','mid','pg'],how='left').dropna(subset=['pf'])
        e2=e2[e2.pf>0]
        base=e2.r_hat*e2.f_opp*e2.f_home*e2.m_hat
        w=e2.rn/(e2.rn+20); f_m=(1+w*(e2.pf/e2.f_opp-1)).clip(0.85,1.15)   # method: shrink n/(n+20) toward team factor, cap +/-15%
        f_raw=(e2.pf/e2.f_opp)
        X=sm.add_constant(np.log(e2.pf.clip(0.2,5)))
        fit=sm.GLM(e2.y,X,family=sm.families.Poisson(),offset=np.log(np.clip(base,1e-6,None))).fit()
        X2=sm.add_constant(np.log(e2.pf.clip(0.2,5)))
        fit0=sm.GLM(e2.y,X2,family=sm.families.Poisson(),offset=np.log(np.clip(e2.r_hat*e2.f_home*e2.m_hat,1e-6,None))).fit()
        print('\n==== S3b position-vs-opponent factor',stat,'same-venue' if venue_match else 'all venues','N=%d'%len(e2),'median player-games behind factor=%.0f'%e2.rn.median(),'sd(log pf)=%.3f'%np.log(e2.pf.clip(0.2,5)).std())
        print('  deviance: base (rate x team opp factor x home) %.4f | x method factor (shrunk n/(n+20), cap 15%%) %.4f | x raw factor replacing team factor %.4f'%(pdev(e2.y,base),pdev(e2.y,base*f_m),pdev(e2.y,e2.r_hat*e2.f_home*e2.m_hat*e2.pf)))
        print('  GLM coef on log(pos factor) given team-level factor already applied: %.3f [se %.3f]  (1 = full signal, 0 = noise)'%(np.asarray(fit.params)[1],np.asarray(fit.bse)[1]))
        print('  GLM coef on log(pos factor) with NO team-level opp factor: %.3f [se %.3f]'%(np.asarray(fit0.params)[1],np.asarray(fit0.bse)[1]))
# ---------- S4 correlations
d,e,t=out['Sh']
st=d[d.start&(d.pg!='GK')].copy(); st['rest']=st['T']-st.y
g=st.groupby('key'); st['n']=g.y.transform('size'); x=st[st.n>=10].copy(); g=x.groupby('key')
x['yd']=x.y-g.y.transform('mean'); x['rd']=x.rest-g.rest.transform('mean'); x['Td']=x['T']-g['T'].transform('mean')
print('\n== S4 within player-season correlations (starters >=10 starts): corr(player shots, rest-of-team shots)=%.3f ; corr(player shots, team shots)=%.3f ; N=%d'%(x.yd.corr(x.rd),x.yd.corr(x.Td),len(x)))
for pg,xx in x.groupby('pg'): print('   ',pg,'rest %.3f team %.3f'%(xx.yd.corr(xx.rd),xx.yd.corr(xx.Td)))
x9=x[x.Min>=90]; print('   full-90 only: rest %.3f'%(x9.yd.corr(x9.rd)))
# ---------- S6 pricing-function calibration
m=pd.read_pickle('data_fbref/misc.pkl'); m=m[m.ok&m.start&(m.season>=2023)&(m.pg!='GK')]
mdist={pg:(x.Min.values/90) for pg,x in m.groupby('pg')}
def nb_sf(k,mu,phi):
    if phi<=1.0001: return poisson.sf(k-1,mu)
    r=mu/(phi-1); p=r/(r+mu); return nbinom.sf(k-1,r,p)
for stat,K in [('Sh',5),('SoT',10),('Tkl',8)]:
    d,e,t=out[stat]
    g=d.groupby('key'); d['loo']=(g['y'].transform('sum')-d.y+K*d.r90)/((g['Min'].transform('sum')-d.Min)/90+K)
    x=d[d.start&(d.pg!='GK')].copy(); x['n']=x.groupby('key').y.transform('size'); x=x[x.n>=10]
    rows=[]
    for line in [1,2,3]:
        yb=(x.y>=line).values.astype(float)
        preds={}
        mu_mean=(x.loo*x.pg.map(lambda p: mdist[p].mean())).values
        preds['Poisson, mean minutes']=poisson.sf(line-1,mu_mean)
        preds['NB 1.2, mean minutes']=np.array([nb_sf(line,mu,1.2) for mu in mu_mean])
        mix=np.zeros(len(x)); mixnb=np.zeros(len(x))
        for pg in x.pg.unique():
            idx=(x.pg==pg).values; fr=np.random.default_rng(0).choice(mdist[pg],400)
            mu=np.outer(x.loo.values[idx],fr); mix[idx]=poisson.sf(line-1,mu).mean(axis=1)
        preds['Poisson, minutes mixture']=mix
        preds['Poisson, ACTUAL minutes (oracle)']=poisson.sf(line-1,(x.loo*x.Min/90).values)
        for nm,p in preds.items():
            p=np.clip(p,1e-6,1-1e-6); ll=-(yb*np.log(p)+(1-yb)*np.log(1-p)).mean()
            rows.append({'stat':stat,'line':'%d+'%line,'model':nm,'obs':yb.mean(),'pred':p.mean(),'bias(pred-obs)':p.mean()-yb.mean(),'logloss':ll,'brier':((p-yb)**2).mean()})
    print('\n==== S6',stat,'pricing-function check, starters with >=10 starts, LOO-shrunk season rate, N=%d'%len(x)); print(pd.DataFrame(rows).to_string(index=False))
    # by position bias for 1+ line
    if stat=='Sh':
        for pg in ['ST','W','CB','CM']:
            idx=(x.pg==pg).values; mu=(x.loo[idx]*mdist[pg].mean()).values
            fr=np.random.default_rng(0).choice(mdist[pg],400)
            print('   %s: obs P(1+)=%.3f  Poisson-mean-min %.3f  NB1.2-mean-min %.3f  Poisson-mixture %.3f | obs P(2+)=%.3f  Pois %.3f NB1.2 %.3f mix %.3f'%(pg,(x.y[idx]>=1).mean(),poisson.sf(0,mu).mean(),np.mean([nb_sf(1,u,1.2) for u in mu]),poisson.sf(0,np.outer(x.loo.values[idx],fr)).mean(), (x.y[idx]>=2).mean(),poisson.sf(1,mu).mean(),np.mean([nb_sf(2,u,1.2) for u in mu]),poisson.sf(1,np.outer(x.loo.values[idx],fr)).mean()))
