# NFL Prediction Model — Real Data Layer

This package removes the artificial player/team-data path. It downloads real SportsDataIO NFL data and caches it locally as Parquet.

Confirmed feeds used:
- Injuries All: `/v3/nfl/stats/json/Injuries/{season}/{week}`
- Player Game Stats by Week Final: `/v3/nfl/stats/json/PlayerGameStatsByWeekFinal`
- Team Game Stats: `/v3/nfl/scores/json/TeamGameStats/{season}/{week}`
- Schedules / team and player identity feeds as available

SportsDataIO documents PlayerGame records and TeamGame records as the underlying box-score/stat feeds, and PlayerID is the persistent player identifier. The model only uses completed games prior to the prediction week when constructing historical features.

IMPORTANT: the historical data itself cannot be bundled into this ZIP because it must be downloaded with the user's private SportsDataIO key. Use the app's “Build/Update REAL historical data” button after adding the key to Streamlit Secrets.
