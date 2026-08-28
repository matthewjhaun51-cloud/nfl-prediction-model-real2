import requests, time
from pathlib import Path
import json

BASE='https://api.sportsdata.io/v3/nfl'
class SportsDataError(Exception): pass

def get(path,key,timeout=30):
    if not key: raise SportsDataError('SPORTSDATA_API_KEY is missing.')
    url=f'{BASE}/{path.lstrip("/")}'
    r=requests.get(url,headers={'Ocp-Apim-Subscription-Key':key},timeout=timeout)
    if r.status_code!=200: raise SportsDataError(f'{r.status_code} for {url}: {r.text[:300]}')
    return r.json()

def injuries(season,week,key): return get(f'stats/json/Injuries/{season}/{week}',key)
def player_stats_week(season,week,key): return get(f'stats/json/PlayerGameStatsByWeekFinal/{season}/{week}',key)
def team_stats_week(season,week,key): return get(f'scores/json/TeamGameStats/{season}/{week}',key)
def scores_week(season,week,key): return get(f'scores/json/ScoresByWeekFinal/{season}/{week}',key)
def teams(key): return get('scores/json/TeamsBasic',key)
def players(key): return get('scores/json/PlayersByAvailable',key)
def depth_charts_active(key): return get('scores/json/DepthCharts',key)
def schedules(season,key): return get(f'scores/json/Schedules/{season}',key)

def cached_json(name, fetcher, force=False):
    p=Path('data/cache')/f'{name}.json'; p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists() and not force: return json.loads(p.read_text())
    data=fetcher(); p.write_text(json.dumps(data)); return data
