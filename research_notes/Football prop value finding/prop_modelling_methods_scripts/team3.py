import pandas as pd, numpy as np, warnings
from scipy.stats import poisson, nbinom
warnings.filterwarnings('ignore')
t=pd.read_pickle('data_fbref/team_long.pkl'); t=t[(t.season>=2014)&(t.season<=2025)].sort_values(['date','mid']).reset_index(drop=True)
def pdev(y,mu): mu=np.clip(mu,1e-6,None); return 2*np.mean(np.where(y>0,y*np.log(y/mu),0)-(y-mu))
VEN={'Shots':1.227,'Corners':1.239,'Yellow':0.867,'SoT':1.218,'Fouls':0.970}
def sf(k,mu,phi):
    if phi<=1.0005: return poisson.sf(k-1,mu)
    r=mu/(phi-1); return nbinom.sf(k-1,r,r/(r+mu))
for k,K in [('Shots',7),('Corners',14),('SoT',8),('Yellow',30),('Fouls',10)]:
    t['lm']=t.groupby(['lg','season'])[k].transform('mean'); v=np.sqrt(VEN[k]); t['vf']=np.where(t.home==1,v,1/v); t['x']=t[k]/(t.lm*t.vf); t['xraw']=t[k]/t.lm
    def cum(keys,xcol):   # season-to-date mean & n, prior matches
        g=t.groupby(keys); n=g.cumcount(); s=g[xcol].cumsum()-t[xcol]; return np.where(n>0,s/np.maximum(n,1),1.0),n.values
    sh=lambda f,n,K: 1+(n/(n+K))*(f-1)
    ff,nf=cum(['season','team'],'x'); fa,na=cum(['season','opp'],'x')
    A=t.lm*t.vf*sh(ff,nf,K)*sh(fa,na,K)                          # season model, all venues, venue factor measured
    fv,nv=cum(['season','team','home'],'xraw'); av,nav=cum(['season','opp','home'],'xraw')
    # venue model: team at this venue, opponent's against at the opposite venue (opp rows with same 'home' flag of the attacking side)
    lmv=t.groupby(['lg','season','home'])[k].transform('mean')
    t['xv']=t[k]/lmv; fv,nv=cum(['season','team','home'],'xv'); av,nav=cum(['season','opp','home'],'xv')
    B=lmv*sh(fv,nv,K)*sh(av,nav,K)
    B10=lmv*sh(fv,nv,10)*sh(av,nav,10); A10=t.lm*t.vf*sh(ff,nf,10)*sh(fa,na,10)
    A108=t.lm*np.where(t.home==1,1.08,0.92)*sh(ff,nf,10)*sh(fa,na,10); B108=t.lm*np.where(t.home==1,1.08,0.92)*sh(fv,nv,10)*sh(av,nav,10)
    te=(t.season>=2021)&(nf>=5)&(na>=5)
    print(f'{k:8s} N={int(te.sum())} dev: season model(k={K},measured venue) {pdev(t[k][te],A[te]):.4f} | venue-split model {pdev(t[k][te],B[te]):.4f} | average of the two {pdev(t[k][te],((A+B)/2)[te]):.4f} || METHOD as written (1.08/0.92, k=10, avg of season+venue models) {pdev(t[k][te],((A108+B108)/2)[te]):.4f}; mean bias home {(((A108+B108)/2)[te&(t.home==1)]).mean()-t[k][te&(t.home==1)].mean():+.3f} away {(((A108+B108)/2)[te&(t.home==0)]).mean()-t[k][te&(t.home==0)].mean():+.3f}')
    # over-line calibration with season model A
    mu=A[te].values; y=t[k][te].values
    phis=np.arange(1.0,2.21,0.05) if k!='Yellow' else np.arange(0.8,1.4,0.05)
    best=None
    if k!='Yellow':
        ll=[ (nbinom.logpmf(y,mu/(p-1),1/p).mean() if p>1.0005 else poisson.logpmf(y,mu).mean()) for p in phis]; best=phis[int(np.argmax(ll))]
    q=np.quantile(y,[0.3,0.5,0.7,0.85]); lines=sorted(set(int(v) for v in q))
    for L in lines:
        o=(y>L).mean(); print(f'      over {L}.5: obs {o:.3f} | Poisson {sf(L+1,mu,1.0).mean():.3f} | NB 1.2 {sf(L+1,mu,1.2).mean():.3f}'+(f' | NB best phi={best:.2f} {sf(L+1,mu,best).mean():.3f}' if best else ''))
