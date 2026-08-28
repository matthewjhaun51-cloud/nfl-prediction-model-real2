import math
import numpy as np
import pandas as pd
from player_impact import build_player_impact,team_player_adjustment

def _num(s): return pd.to_numeric(s,errors='coerce').fillna(0)
def sigmoid(x): return 1/(1+np.exp(-np.clip(x,-20,20)))

def build_team_ratings(team_games, asof_season, asof_week):
    if team_games.empty:return {}
    d=team_games.copy()
    d=d[(d.Season<asof_season)|((d.Season==asof_season)&(d.Week<asof_week))] if 'Season' in d and 'Week' in d else d
    if d.empty:return {}
    for c in ['Score','OpponentScore','PointDifferential','OffensiveYards','OffensiveYardsPerPlay','Turnovers','OpponentTurnovers','PassingYards','RushingYards','Sacks','OpponentSacks']:
        if c not in d:d[c]=0
        d[c]=_num(d[c])
    d['margin']=d['PointDifferential'] if 'PointDifferential' in d else d['Score']-d['OpponentScore']
    d['net_ypp']=d['OffensiveYardsPerPlay']
    # Recency weighting: recent completed games count more, while every game remains available.
    d=d.sort_values(['Season','Week'])
    d['w']=d.groupby('Team').cumcount()+1
    d['w']=np.sqrt(d['w'])
    def one(g):
        w=g.w.values
        return {'margin':np.average(g.margin,weights=w),'ypp':np.average(g.net_ypp,weights=w),'turnover':np.average(g.Turnovers-g.OpponentTurnovers,weights=w),'pass':np.average(g.PassingYards,weights=w),'rush':np.average(g.RushingYards,weights=w),'sack':np.average(g.Sacks-g.OpponentSacks,weights=w),'games':len(g)}
    return {t:one(g) for t,g in d.groupby('Team')}

def predict_game(home,away,line,total,ratings,player_adj):
    h=ratings.get(home,{}); a=ratings.get(away,{})
    # Empirical team-strength blend. Market is used only as a comparison, not as the projection.
    raw_margin=3.0 + 0.55*(h.get('margin',0)-a.get('margin',0)) + 0.9*(h.get('ypp',0)-a.get('ypp',0)) + 0.18*(h.get('turnover',0)-a.get('turnover',0)) + 0.004*(h.get('pass',0)-a.get('pass',0))
    raw_total=43.0 + 0.012*(h.get('pass',0)+a.get('pass',0)) + 0.01*(h.get('rush',0)+a.get('rush',0))
    raw_margin -= player_adj.get(home,0) * 0.12
    raw_margin += player_adj.get(away,0) * 0.12
    raw_total -= (player_adj.get(home,0)+player_adj.get(away,0))*0.05
    # Convert point edge to probability using an NFL-style empirical spread scale; capped and later calibrated.
    p_cover=float(sigmoid((raw_margin + line)*0.22))
    p_over=float(sigmoid((raw_total-total)*0.20))
    return raw_margin,raw_total,p_cover,p_over

def confidence(p):
    if p>=.67:return 'Extremely Strong'
    if p>=.62:return 'Very Strong'
    if p>=.58:return 'Strong'
    if p>=.55:return 'Moderate'
    if p>=.52:return 'Small Edge'
    return 'Very Weak/Pass'
