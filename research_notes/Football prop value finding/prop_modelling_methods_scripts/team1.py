import pandas as pd, numpy as np, warnings
import statsmodels.api as sm
warnings.filterwarnings('ignore')
pd.set_option('display.width',250); pd.set_option('display.float_format',lambda x:f'{x:.3f}')
d=pd.read_csv('dl/xgabora/data/Matches.csv',low_memory=False)
d['date']=pd.to_datetime(d.MatchDate); d['season']=np.where(d.date.dt.month>=7,d.date.dt.year,d.date.dt.year-1)
L=['E0','E1','D1','I1','SP1','F1']; d=d[d.Division.isin(L)&(d.season>=2012)].copy()
S={'Shots':('HomeShots','AwayShots'),'SoT':('HomeTarget','AwayTarget'),'Corners':('HomeCorners','AwayCorners'),'Fouls':('HomeFouls','AwayFouls'),'Yellow':('HomeYellow','AwayYellow'),'Goals':('FTHome','FTAway')}
d=d.dropna(subset=[c for v in S.values() for c in v])
print('matches',len(d),'by league',d.Division.value_counts().to_dict(),'seasons',d.season.min(),d.season.max(),'last date',d.date.max().date())
d['era']=np.select([d.season<=2018,d.season==2019,d.season==2020,d.season>=2021],['1_2012-18','2_2019-20','3_2020-21 (empty stadia)','4_2021-26'],default='x')
print('\n== T1 home/away means and ratio by era (six leagues pooled)')
r=[]
for era,x in d.groupby('era'):
    row={'era':era,'n':len(x)}
    for k,(h,a) in S.items(): row[k+'_H']=x[h].mean(); row[k+'_A']=x[a].mean(); row[k+'_ratio']=x[h].mean()/x[a].mean()
    r.append(row)
r=pd.DataFrame(r); print(r[['era','n']+[c for c in r.columns if c.endswith('ratio')]].to_string(index=False)); print(r[['era']+[c for c in r.columns if c.endswith('_H') or c.endswith('_A')]].to_string(index=False))
x=d[d.season>=2021]; print('\n2021-26 ratio H/A by league; implied symmetric venue factors (sqrt ratio)')
rr=[]
for lg,y in list(x.groupby('Division'))+[('ALL',x)]:
    row={'lg':lg,'n':len(y)}
    for k,(h,a) in S.items(): row[k]=y[h].mean()/y[a].mean()
    rr.append(row)
rr=pd.DataFrame(rr); print(rr.to_string(index=False)); 
al=rr[rr.lg=='ALL'].iloc[0]; print('venue factors home/away:',{k:(round(np.sqrt(al[k]),3),round(1/np.sqrt(al[k]),3)) for k in S})
# long format team-match
def longf(d):
    out=[]
    for side,o in [('H','A'),('A','H')]:
        t=pd.DataFrame({'lg':d.Division,'season':d.season,'date':d.date,'team':d.HomeTeam if side=='H' else d.AwayTeam,'opp':d.AwayTeam if side=='H' else d.HomeTeam,'home':int(side=='H'),'mid':d.index})
        for k,(h,a) in S.items(): t[k]=d[h] if side=='H' else d[a]; t[k+'_ag']=d[a] if side=='H' else d[h]
        ph=1/d.OddHome; pd_=1/d.OddDraw; pa=1/d.OddAway; tot=ph+pd_+pa
        t['pwin']=(ph/tot) if side=='H' else (pa/tot); t['plose']=(pa/tot) if side=='H' else (ph/tot)
        po=1/d.Over25; pu=1/d.Under25; t['pover']=po/(po+pu)
        out.append(t)
    return pd.concat(out,ignore_index=True)
t=longf(d); t=t.sort_values(['date','mid']).reset_index(drop=True)
x=t[(t.season>=2021)&(t.season<=2025)].copy(); x['ls']=x.lg+x.season.astype(str)
print('\n== T2 dispersion var/mean of TEAM counts per match (2021-26, six leagues): raw | within team-season (for-mean) | conditional on odds GLM (Pearson)')
rows=[]; fits={}
xo=x.dropna(subset=['pwin','pover']).copy(); xo['sup']=xo.pwin-xo.plose
for k in S:
    raw=x[k].var()/x[k].mean()
    g=x.groupby(['ls','team'])[k]; within=((x[k]-g.transform('mean'))**2).sum()/(len(x)-g.ngroups)/x[k].mean()
    X=sm.add_constant(pd.concat([xo[['sup','pover','home']],pd.get_dummies(xo.lg,drop_first=True).astype(float)],axis=1))
    f=sm.GLM(xo[k],X,family=sm.families.Poisson()).fit(); phi=f.pearson_chi2/f.df_resid; fits[k]=f
    # both: odds + team-season for & opp-season against effects (in-sample multiplicative)
    xo['tf']=xo.groupby(['ls','team'])[k].transform('mean'); xo['oa']=xo.groupby(['ls','opp'])[k].transform('mean'); xo['lm']=xo.groupby('ls')[k].transform('mean')
    X2=sm.add_constant(np.column_stack([np.log(np.clip(xo.tf/xo.lm,0.2,5)),np.log(np.clip(xo.oa/xo.lm,0.2,5)),xo.home,xo.sup,xo.pover]))
    f2=sm.GLM(xo[k],X2,family=sm.families.Poisson(),offset=np.log(xo.lm)).fit(); phi2=f2.pearson_chi2/(f2.df_resid-2*xo.groupby(['ls','team']).ngroups)
    rows.append({'stat':k,'mean':x[k].mean(),'raw':raw,'within_team_season':within,'given_odds':phi,'given_odds+team&opp season effects':phi2,'b_sup':f.params['sup'],'b_pover':f.params['pover'],'b_home':f.params['home']})
print(pd.DataFrame(rows).to_string(index=False))
print('\n== T3 predicted team mean by own win probability (home team, P(over2.5)=0.52, league E0), from odds-only Poisson GLM')
grid=[]
for pw in [0.15,0.25,0.35,0.45,0.55,0.65,0.75]:
    pl=(1-pw)*0.62 if pw<0.5 else (1-pw)*0.55; row={'p_win':pw}
    for k,f in fits.items():
        X=pd.DataFrame([[1.0,pw-(1-pw-0.25 if (1-pw-0.25)>0.03 else 0.05),0.52,1]+[0.0]*(len(f.params)-4)],columns=f.params.index); row[k]=float(f.predict(X)[0])
    grid.append(row)
print(pd.DataFrame(grid).to_string(index=False))
print('effect of total-goals expectation: multiplier going from P(over2.5)=0.45 to 0.65:',{k:round(float(np.exp(0.2*f.params['pover'])),3) for k,f in fits.items()})
print('effect of supremacy: multiplier per +0.30 in (p_win - p_lose):',{k:round(float(np.exp(0.3*f.params['sup'])),3) for k,f in fits.items()})
# T4 residual correlations
print('\n== T4 correlations between match counts (2021-26): raw and residual after odds GLM (Pearson residuals)')
for k,f in fits.items(): xo['r_'+k]=(xo[k]-f.fittedvalues)/np.sqrt(f.fittedvalues)
w=xo[xo.home==1].set_index('mid'); a=xo[xo.home==0].set_index('mid')
pairs=[('own Shots','own Corners',w.Shots,w.Corners,w.r_Shots,w.r_Corners),('own Shots','own SoT',w.Shots,w.SoT,w.r_Shots,w.r_SoT),('own Shots','own Goals',w.Shots,w.Goals,w.r_Shots,w.r_Goals),('own SoT','own Goals',w.SoT,w.Goals,w.r_SoT,w.r_Goals),('own Corners','own Goals',w.Corners,w.Goals,w.r_Corners,w.r_Goals),
 ('home Shots','away Shots',w.Shots,a.Shots,w.r_Shots,a.r_Shots),('home Corners','away Corners',w.Corners,a.Corners,w.r_Corners,a.r_Corners),('home Yellow','away Yellow',w.Yellow,a.Yellow,w.r_Yellow,a.r_Yellow),('home Fouls','away Fouls',w.Fouls,a.Fouls,w.r_Fouls,a.r_Fouls),
 ('own Fouls','own Yellow',w.Fouls,w.Yellow,w.r_Fouls,w.r_Yellow),('own Shots','opp Corners',w.Shots,a.Corners,w.r_Shots,a.r_Corners),('own Shots','opp Yellow',w.Shots,a.Yellow,w.r_Shots,a.r_Yellow),('own Corners','opp Yellow',w.Corners,a.Yellow,w.r_Corners,a.r_Yellow),('own Goals','opp Yellow',w.Goals,a.Yellow,w.r_Goals,a.r_Yellow),('own Goals','own Yellow',w.Goals,w.Yellow,w.r_Goals,w.r_Yellow),('home Goals','away Goals',w.Goals,a.Goals,w.r_Goals,a.r_Goals)]
for n1,n2,u,v,ru,rv in pairs: print('  %-12s vs %-13s raw %.3f  residual %.3f'%(n1,n2,u.corr(v),ru.corr(rv)))
tc=w.Corners+a.Corners; tg=w.Goals+a.Goals; ty=w.Yellow+a.Yellow; ts=w.Shots+a.Shots; tf=w.Fouls+a.Fouls
print('  totals: corners~goals %.3f corners~shots %.3f yellows~fouls %.3f yellows~goals %.3f shots~goals %.3f'%(tc.corr(tg),tc.corr(ts),ty.corr(tf),ty.corr(tg),ts.corr(tg)))
print('  match TOTAL var/mean: corners %.3f shots %.3f yellows %.3f fouls %.3f goals %.3f | sum of means'%(tc.var()/tc.mean(),ts.var()/ts.mean(),ty.var()/ty.mean(),tf.var()/tf.mean(),tg.var()/tg.mean()),round(tc.mean(),2),round(ts.mean(),2),round(ty.mean(),2),round(tf.mean(),2))
print('  corners per shot (own): %.3f ; regression own corners on own shots slope %.3f'%(w.Corners.sum()/w.Shots.sum(),np.polyfit(w.Shots,w.Corners,1)[0]))
# T5 team shrink k
print('\n== T5 shrink constant for team per-match rates within a season (matches at which weight on own ratio = 0.5); 2015-26 league-seasons')
y=t[(t.season>=2015)&(t.season<=2025)].copy(); y['ls']=y.lg+y.season.astype(str); rows=[]
for k in ['Shots','SoT','Corners','Fouls','Yellow','Goals']:
    for col,lab in [(k,'for'),(k+'_ag','against')]:
        ks=[]; cvs=[]
        for ls,z in y.groupby('ls'):
            g=z.groupby('team')[col]; mu=z[col].mean(); n=g.size(); mt=g.mean(); 
            resid_var=((z[col]-g.transform('mean'))**2).sum()/(len(z)-g.ngroups)   # within-team match variance
            S_=(n*(mt-mu)**2).sum(); tau2=(S_-(len(n)-1)*resid_var)/(n.sum()-(n**2).sum()/n.sum())
            ks.append((resid_var,tau2,mu))
        rv=np.mean([a for a,b,c in ks]); t2=np.mean([b for a,b,c in ks]); mu=np.mean([c for a,b,c in ks])
        rows.append({'stat':k,'side':lab,'mean':mu,'between-team true sd':np.sqrt(max(t2,0)),'cv_true':np.sqrt(max(t2,0))/mu,'within var/mean':rv/mu,'k_matches':rv/t2 if t2>0 else np.inf})
print(pd.DataFrame(rows).to_string(index=False))
t.to_pickle('data_fbref/team_long.pkl')
