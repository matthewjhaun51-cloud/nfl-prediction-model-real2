import os,streamlit as st,pandas as pd
from sportsdata_client import injuries,depth_charts_active
from historical_data import backfill,load_history
from model_engine import build_team_ratings,predict_game,confidence
from live import get_live_odds,flatten_odds

st.set_page_config(page_title='NFL Quant Model',page_icon='🏈',layout='wide')
st.title('🏈 NFL Quant Prediction Model')
st.caption('Real SportsDataIO player/team statistics + live injuries + sportsbook market')
with st.sidebar:
 season=st.number_input('Season',2026,2035,2026);week=st.selectbox('Week',range(1,19),index=0)
 sports_key=st.text_input('SportsDataIO API key',value=st.secrets.get('SPORTSDATA_API_KEY',os.getenv('SPORTSDATA_API_KEY','')),type='password')
 odds_key=st.text_input('The Odds API key',value=st.secrets.get('ODDS_API_KEY',os.getenv('ODDS_API_KEY','')),type='password')
 seasons=st.multiselect('Historical seasons to build',list(range(2018,2026)),default=[2023,2024,2025])
 if st.button('⬇️ Build/Update REAL historical data',use_container_width=True):
  if not sports_key: st.error('SportsDataIO key required.');st.stop()
  bar=st.progress(0); total=max(1,len(seasons)*18); count=0
  def prog(s,w):
   nonlocal count
   count+=1;bar.progress(min(count/total,1.0))
  with st.spinner('Downloading real team and player game data from SportsDataIO...'):
   backfill(seasons,range(1,19),sports_key,prog)
  st.success('Historical data cache updated. No synthetic player/team statistics were generated.')
refresh=st.button('🔄 REFRESH — RUN LIVE PREDICTIONS',type='primary',use_container_width=True)
if refresh:
 if not sports_key or not odds_key:st.error('Both API keys are required.');st.stop()
 try:
  injuries_now=injuries(season,week,sports_key)
  # Depth chart call is verified by the user's endpoint list; if the account uses a different exact path,
  # the injury data still remains available and the app reports the depth-chart error rather than fabricating it.
  try: depth=depth_charts_active(sports_key)
  except Exception as e: depth=[];st.warning(f'Depth chart feed unavailable: {e}')
  players,teams=load_history()
  if players.empty or teams.empty:
   st.error('REAL HISTORICAL DATA REQUIRED — click “Build/Update REAL historical data” first. No artificial team/player values are used.')
   st.stop()
  ratings=build_team_ratings(teams,season,week)
  impact=__import__('player_impact').build_player_impact(players,season,week)
  adj=__import__('player_impact').team_player_adjustment(impact,injuries_now,depth)
  games=flatten_odds(get_live_odds(odds_key));rows=[]
  for g in games:
   if g.get('home_spread') is None or g.get('total') is None:continue
   ms,mt,ps,po=predict_game(g['home_team'],g['away_team'],g['home_spread'],g['total'],ratings,adj)
   rows += [dict(game_id=g['game_id'],away_team=g['away_team'],home_team=g['home_team'],market='Spread',market_line=g['home_spread'],model_projection=-ms,edge=(-ms)-g['home_spread'],probability=ps,confidence=confidence(ps),recommendation=('BET' if ps>=.58 else 'LEAN' if ps>=.55 else 'PASS'),injury_records=len(injuries_now)),dict(game_id=g['game_id'],away_team=g['away_team'],home_team=g['home_team'],market='Total',market_line=g['total'],model_projection=mt,edge=mt-g['total'],probability=po,confidence=confidence(po),recommendation=('BET' if po>=.58 else 'LEAN' if po>=.55 else 'PASS'),injury_records=len(injuries_now))]
  st.success(f'Live refresh complete: {len(injuries_now)} injury records loaded; {len(impact)} historical player records used.')
  st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
 except Exception as e:
  st.error(f'Live prediction refresh failed: {e}')

st.divider();st.subheader('Data status')
players,teams=load_history();c1,c2=st.columns(2);c1.metric('Historical player-game rows',len(players));c2.metric('Historical team-game rows',len(teams))
