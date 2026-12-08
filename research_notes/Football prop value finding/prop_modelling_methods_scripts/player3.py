import pandas as pd, numpy as np, warnings
from scipy.stats import poisson, nbinom
warnings.filterwarnings('ignore')
s=pd.read_pickle('data_fbref/summary.pkl'); s=s[s.ok].copy(); m=pd.read_pickle('data_fbref/misc.pkl'); m=m[m.ok&(m.season>=2023)].copy()
def prep(d,stat,K):
    d=d.copy(); d['y']=d[stat]; d['key']=d.pid+'_'+d.season.astype(str)+'_'+d.Team
    st=d[d.start&(d.pg!='GK')].copy()   # starts only for the rate (avoids sub-appearance rate inflation)
    pri=st.groupby('pg').apply(lambda x: x.y.sum()/x.Min.sum()*90); mf=st.groupby('pg').Min.mean()/90
    g=st.groupby('key'); st['n']=g.y.transform('size'); st=st[st.n>=10].copy(); g=st.groupby('key')
    st['loo']=(g.y.transform('sum')-st.y+K*st.pg.map(pri))/((g.Min.transform('sum')-st.Min)/90+K)
    st['mu_mean']=st.loo*st.pg.map(mf); st['mu_act']=st.loo*st.Min/90
    return st
def ll_nb1(y,mu,phi):
    if phi<=1.0005: return poisson.logpmf(y,mu).mean()
    r=mu/(phi-1); return nbinom.logpmf(y,r,r/(r+mu)).mean()
def ll_nb2(y,mu,size): return nbinom.logpmf(y,size,size/(size+mu)).mean()
def sf_nb1(k,mu,phi):
    if phi<=1.0005: return poisson.sf(k-1,mu)
    r=mu/(phi-1); return nbinom.sf(k-1,r,r/(r+mu))
print('Predictive dispersion: NB fitted around LOO-shrunk rate (starts only). phi = var/mean (NB1, the method\'s form); size = NB2 shape')
for d,stat,K in [(s,'Sh',5),(s,'SoT',10),(s,'Tkl',8),(m,'Fls',8),(m,'Fld',5),(m,'TklW',10)]:
    st=prep(d,stat,K); y=st.y.values
    for nm,mu in [('mean-minutes',st.mu_mean.values),('actual-minutes',st.mu_act.values)]:
        mu=np.clip(mu,1e-4,None)
        phis=np.arange(1.0,1.61,0.02); l1=[ll_nb1(y,mu,p) for p in phis]; bp=phis[int(np.argmax(l1))]
        sizes=[1,1.5,2,3,4,5,6,8,10,15,20,30,50,100,1000]; l2=[ll_nb2(y,mu,z) for z in sizes]; bs=sizes[int(np.argmax(l2))]
        o1=(y>=1).mean(); o2=(y>=2).mean(); o3=(y>=3).mean()
        print(f'{stat:5s} {nm:15s} N={len(y):6d} mean={y.mean():.3f} predmean={mu.mean():.3f} | best phi={bp:.2f} ll(Pois)={l1[0]:.5f} ll(NB1 best)={max(l1):.5f} ll(NB1 1.2)={ll_nb1(y,mu,1.2):.5f} | best NB2 size={bs} ll={max(l2):.5f}'
              f' | P1+ obs {o1:.3f} Pois {poisson.sf(0,mu).mean():.3f} NB1.2 {sf_nb1(1,mu,1.2).mean():.3f} best {sf_nb1(1,mu,bp).mean():.3f} | P2+ obs {o2:.3f} Pois {poisson.sf(1,mu).mean():.3f} NB1.2 {sf_nb1(2,mu,1.2).mean():.3f} best {sf_nb1(2,mu,bp).mean():.3f} | P3+ obs {o3:.3f} Pois {poisson.sf(2,mu).mean():.3f} NB1.2 {sf_nb1(3,mu,1.2).mean():.3f}')
    # by mean band best phi (mean minutes)
    mu=np.clip(st.mu_mean.values,1e-4,None); b=pd.cut(mu,[0,0.5,1,1.5,2.5,10]); r=[]
    for c in b.categories:
        i=(b==c); 
        if i.sum()<800: continue
        l=[ll_nb1(y[i],mu[i],p) for p in np.arange(1.0,1.81,0.02)]; r.append((str(c),int(i.sum()),round(float(np.arange(1.0,1.81,0.02)[int(np.argmax(l))]),2)))
    print('      best phi by predicted-mean band (mean-minutes):',r)
    # sample-size dependence: few prior starts -> larger predictive phi? emulate by subsampling 8 other starts
