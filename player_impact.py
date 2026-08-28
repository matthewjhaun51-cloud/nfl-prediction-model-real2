import numpy as np
import pandas as pd


def num(df,col): return pd.to_numeric(df[col],errors='coerce').fillna(0) if col in df else pd.Series(0,index=df.index)

def build_player_impact(player_games, asof_season, asof_week):
    if player_games.empty: return pd.DataFrame(columns=['PlayerID','Team','Position','impact'])
    d=player_games.copy()
    if 'Season' in d: d=d[(d.Season<asof_season)|((d.Season==asof_season)&(d.Week<asof_week))]
    if d.empty: return pd.DataFrame(columns=['PlayerID','Team','Position','impact'])
    d['usage']=(num(d,'PassingAttempts')+num(d,'RushingAttempts')+num(d,'Targets')).clip(lower=0)
    d['production']=(num(d,'PassingYards')/20+num(d,'PassingTouchdowns')*6-num(d,'PassingInterceptions')*5+num(d,'RushingYards')/10+num(d,'ReceivingYards')/10+num(d,'RushingTouchdowns')*6+num(d,'ReceivingTouchdowns')*6)
    d['impact_raw']=d.production + 0.25*d.usage
    g=d.groupby(['PlayerID','Team','Position'],dropna=False).agg(impact_raw=('impact_raw','sum'),games=('GameKey','nunique') if 'GameKey' in d else ('impact_raw','size'),usage=('usage','mean')).reset_index()
    g['impact_per_game']=g.impact_raw/g.games.clip(lower=1)
    # Shrink small samples toward zero. This is deliberately empirical, not a hard-coded player value.
    g['impact']=g.impact_per_game*(g.games/(g.games+5))
    return g[['PlayerID','Team','Position','impact','games','usage']].sort_values('impact',ascending=False)

def team_player_adjustment(impact, injuries, depth=None):
    if impact.empty or not injuries: return {}
    inj=pd.DataFrame(injuries)
    if inj.empty or 'PlayerID' not in inj or 'PlayerID' not in impact: return {}
    out={}
    for _,r in inj.iterrows():
        pid=r.get('PlayerID'); hit=impact[impact.PlayerID==pid]
        if hit.empty: continue
        status=str(r.get('Status') or r.get('InjuryStatus') or '').lower()
        if any(s in status for s in ['out','ir','inactive']): factor=1.0
        elif any(s in status for s in ['questionable','doubtful','limited']): factor=0.5
        else: continue
        team=hit.iloc[0].get('Team'); out[team]=out.get(team,0)+float(hit.iloc[0]['impact'])*factor
    return out
