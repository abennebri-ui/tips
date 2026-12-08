import sys, pyreadr, pandas as pd, numpy as np
D='data_fbref/'
def load(kind, cols):
    out=[]
    for c in ['ENG','ESP','ITA','GER','FRA']:
        df=list(pyreadr.read_r(f'{D}{c}_{kind}.rds').values())[0]
        df=df[['MatchURL','Match_Date','Home_Team','Away_Team','Team','Home_Away','Player','Player_Href','Pos','Min','Season_End_Year']+cols].copy()
        df['lg']=c; df['ord']=np.arange(len(df)); out.append(df)
    df=pd.concat(out,ignore_index=True)
    for c in ['Min']+cols: df[c]=pd.to_numeric(df[c],errors='coerce')
    df=df.dropna(subset=['Min'])
    df['season']=df['Season_End_Year'].astype(int)
    df['mid']=df['MatchURL'].str.extract(r'matches/([0-9a-f]+)/')[0]
    df['pid']=df['Player_Href'].str.extract(r'players/([0-9a-f]+)/')[0]
    df['tm']=df['mid']+'_'+df['Home_Away']
    # starter detection via slot walk
    df=df.sort_values(['lg','season','mid','Home_Away','ord']).reset_index(drop=True)
    mins=df['Min'].values; tm=df['tm'].values
    st=np.zeros(len(df),dtype=bool); cum=0; prev=None
    for i in range(len(df)):
        if tm[i]!=prev: st[i]=True; cum=mins[i]; prev=tm[i]
        elif cum>=90 or cum+mins[i]>90: st[i]=True; cum=mins[i]
        else: cum+=mins[i]
    df['start']=st
    n=df.groupby('tm')['start'].transform('sum'); df['ok']=(n==11)
    p=df['Pos'].fillna('').str.split(',').str[0]
    g={'FW':'ST','LW':'W','RW':'W','LM':'W','RM':'W','AM':'AM','CM':'CM','DM':'CM','LB':'FB','RB':'FB','WB':'FB','CB':'CB','GK':'GK'}
    df['pg']=p.map(g).fillna('OTH')
    return df
m=load('misc',['CrdY','CrdR','Fls','Fld','Crs','TklW','Off'])
m.to_pickle('data_fbref/misc.pkl')
s=load('summary',['Sh','SoT','Tkl','Int','Blocks','Touches','Gls','PK','PKatt','xG_Expected','CrdY'])
s.to_pickle('data_fbref/summary.pkl')
for nm,df in [('misc',m),('summary',s)]:
    print(nm, df.shape, 'ok share', df['ok'].mean().round(3))
    print(df.groupby(['lg','season'])['mid'].nunique().unstack(0).to_string())
    print(df[df.ok&df.start].groupby('pg').size().to_string())
