import pandas as pd, numpy as np, warnings, glob
import statsmodels.api as sm
warnings.filterwarnings('ignore')
pd.set_option('display.width',250); pd.set_option('display.float_format',lambda x:f'{x:.4f}')
t=pd.read_pickle('data_fbref/team_long.pkl'); t=t[(t.season>=2014)&(t.season<=2025)].sort_values(['date','mid']).reset_index(drop=True)
def pdev(y,mu): mu=np.clip(mu,1e-6,None); return 2*np.mean(np.where(y>0,y*np.log(y/mu),0)-(y-mu))
VEN={'Shots':1.227,'SoT':1.218,'Corners':1.239,'Fouls':0.970,'Yellow':0.867}
KS={'Shots':7,'SoT':8,'Corners':14,'Fouls':10,'Yellow':30}
res=[]
for k in ['Shots','SoT','Corners','Fouls','Yellow']:
    t['lm']=t.groupby(['lg','season'])[k].transform('mean'); v=np.sqrt(VEN[k]); t['vf']=np.where(t.home==1,v,1/v)
    t['x_for']=t[k]/(t.lm*t.vf); t['x_ag']=t[k]/(t.lm*t.vf)      # against: same value keyed by opponent
    preds={}
    for h in ['season',3,5,10,20,40,1e9]:
        lam=1.0 if h=='season' else 0.5**(1/h)
        def ew(keycol,xcol):
            num=np.zeros(len(t)); den=np.zeros(len(t))
            for _,idx in t.groupby(keycol).indices.items():
                n=0.0; dn=0.0; ps=None
                xs=t[xcol].values[idx]; ss=t.season.values[idx]
                for j,i in enumerate(idx):
                    if h=='season' and ps is not None and ss[j]!=ps: n=0.0; dn=0.0
                    num[i]=n; den[i]=dn; n=lam*n+xs[j]; dn=lam*dn+1; ps=ss[j]
            return num,den
        nf,df_=ew('team','x_for'); na,da=ew('opp','x_ag')
        K=KS[k]; ff=1+(df_/(df_+K))*(np.where(df_>0,nf/np.maximum(df_,1e-9),1)-1); fa=1+(da/(da+K))*(np.where(da>0,na/np.maximum(da,1e-9),1)-1)
        preds[h]=t.lm*t.vf*ff*fa
    te=(t.season>=2021)
    row={'stat':k,'N':int(te.sum()),'league-mean x venue only':pdev(t[k][te],(t.lm*t.vf)[te])}
    for h,p in preds.items(): row['hl='+('season-to-date' if h=='season' else 'inf(all history)' if h==1e9 else str(h))]=pdev(t[k][te],p[te])
    # odds
    z=t.dropna(subset=['pwin','pover']).copy(); z['sup']=z.pwin-z.plose; z['pavg']=preds[20][z.index]; z['pavg_s']=preds['season'][z.index]
    tr=z[z.season<=2020]; ts=z[z.season>=2021]
    def fit(cols,off):
        X=sm.add_constant(tr[cols]); f=sm.GLM(tr[k],X,family=sm.families.Poisson(),offset=np.log(tr[off])).fit(); return f,f.predict(sm.add_constant(ts[cols]),offset=np.log(ts[off]))
    z['base']=z.lm*z.vf; z=z[np.isfinite(z.sup)&np.isfinite(z.pover)&(z.pavg>0)]; tr=z[z.season<=2020]; ts=z[z.season>=2021]
    f1,p1=fit(['sup','pover'],'base'); row['[odds sample] odds-only GLM']=pdev(ts[k],p1)
    row['[odds sample] team avgs hl=20']=pdev(ts[k],ts.pavg)
    tr=tr.assign(lr=np.log(tr.pavg/tr.base)); ts=ts.assign(lr=np.log(ts.pavg/ts.base))
    f2,p2=fit(['sup','pover','lr'],'base'); row['[odds sample] odds + team avgs GLM']=pdev(ts[k],p2); row['coef sup/pover/log(avg-ratio)']='%.2f / %.2f / %.2f'%tuple(np.asarray(f2.params)[1:4])
    res.append(row)
r=pd.DataFrame(res).set_index('stat').T; print('== T6/T8 out-of-sample mean Poisson deviance for TEAM counts, test seasons 2021/22-2025/26 (six leagues). Lower is better.'); print(r.to_string())
# ---------------- T7 referees (EPL)
fs=sorted(glob.glob('dl/fdatasets/datasets/premier-league/season-*.csv')); out=[]
for f in fs:
    yy=f[-8:-4]; 
    if int(yy[:2])>50 or int(yy[:2])<12: continue
    x=pd.read_csv(f,encoding='latin1'); 
    if 'Referee' not in x.columns: continue
    x['season']=2000+int(yy[:2]); out.append(x[['season','Referee','HY','AY','HR','AR','HF','AF','HomeTeam','AwayTeam']])
e=pd.concat(out).dropna(); e['Referee']=e.Referee.str.strip().str.replace(r'\s+',' ',regex=True)
e['Y']=e.HY+e.AY; e['F']=e.HF+e.AF; e['lm']=e.groupby('season').Y.transform('mean'); e['lf']=e.groupby('season').F.transform('mean')
print('\n== T7 EPL referees',e.season.min(),'-',e.season.max(),'matches',len(e),'referees',e.Referee.nunique(),'mean yellows/match by season:',e.groupby('season').Y.mean().round(2).to_dict())
# team effects removed: expected given teams (season team for-means, multiplicative)
hy=e.groupby(['season','HomeTeam']).HY.transform('mean'); ay=e.groupby(['season','AwayTeam']).AY.transform('mean'); e['expY']=hy+ay
hf=e.groupby(['season','HomeTeam']).HF.transform('mean'); af=e.groupby(['season','AwayTeam']).AF.transform('mean'); e['expF']=hf+af
for lab,y,ex,phi in [('yellows',e.Y,e.lm,1.11),('yellows | teams',e.Y,e.expY,1.11),('fouls',e.F,e.lf,1.36),('fouls | teams',e.F,e.expF,1.36)]:
    g=pd.DataFrame({'ref':e.Referee,'y':y,'ex':ex}).groupby('ref').agg(y=('y','sum'),ex=('ex','sum'),n=('y','size')); g=g[g.n>=5]
    r_=g.y/g.ex; m=g.y.sum()/g.ex.sum(); S_=(g.ex*(r_-m)**2).sum(); tau2=(S_-(len(g)-1)*phi*m)/(g.ex.sum()-(g.ex**2).sum()/g.ex.sum())
    mpm=(ex.mean()); 
    print('  %-16s referees=%d  true SD of referee multiplier=%.3f  (noise var/mean used %.2f)  k=%.1f matches for 50%% weight | raw range of multipliers (refs with 50+ matches): %.2f-%.2f'%(lab,len(g),np.sqrt(max(tau2,0)),phi,phi*m/(tau2*mpm) if tau2>0 else np.inf,r_[g.n>=50].min(),r_[g.n>=50].max()))
# persistence: season t vs t+1 referee mean ratio (min 10 matches both)
a=e.assign(ry=e.Y/e.expY,rf=e.F/e.expF).groupby(['Referee','season']).agg(n=('Y','size'),ry=('ry','mean'),rf=('rf','mean'),y=('Y','mean')).reset_index()
b=a.assign(season=a.season-1); mm=a.merge(b,on=['Referee','season'],suffixes=('','_next')); mm=mm[(mm.n>=10)&(mm.n_next>=10)]
print('  season-to-next-season correlation of referee ratio (>=10 matches both seasons, n=%d pairs; mean matches %.1f): yellows %.3f, fouls %.3f'%(len(mm),mm.n.mean(),mm.ry.corr(mm.ry_next),mm.rf.corr(mm.rf_next)))
print('  regression slope next~this: yellows %.3f fouls %.3f'%(np.polyfit(mm.ry,mm.ry_next,1)[0],np.polyfit(mm.rf,mm.rf_next,1)[0]))
print('  cards per foul by season:',(e.groupby('season').Y.sum()/e.groupby('season').F.sum()).round(3).to_dict())
