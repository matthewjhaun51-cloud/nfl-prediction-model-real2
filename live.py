import requests
ODDS_URL='https://api.the-odds-api.com/v4/sports/americanfootball_nfl/odds'
def get_live_odds(api_key,regions='us',markets='spreads,totals'):
 r=requests.get(ODDS_URL,params={'apiKey':api_key,'regions':regions,'markets':markets,'oddsFormat':'american'},timeout=30);r.raise_for_status();return r.json()
def flatten_odds(raw):
 rows=[]
 for g in raw:
  ss=[];ts=[]
  for b in g.get('bookmakers',[]):
   for m in b.get('markets',[]):
    if m['key']=='spreads':ss+=m.get('outcomes',[])
    if m['key']=='totals':ts+=m.get('outcomes',[])
  home=g['home_team'];away=g['away_team'];hs=next((x.get('point') for x in ss if x.get('name')==home),None);tot=next((x.get('point') for x in ts),None)
  rows.append({'game_id':g.get('id'),'home_team':home,'away_team':away,'home_spread':hs,'total':tot})
 return rows
