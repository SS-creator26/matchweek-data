# Matchweek data

Premier League results and fixtures for the Matchweek TV app.

A GitHub Action runs every hour, fetches results from football-data.org and saves them to `season.json`. The TV reads that file when the app opens and every 30 minutes after that.

## Set-up

1. Create a free key at https://www.football-data.org/client/register
2. In this repository open **Settings > Secrets and variables > Actions > New repository secret**
3. Name it `FOOTBALL_DATA_KEY`, paste the key as the value and save. Never put the key in a file here.
4. Open **Actions > Update results > Run workflow**

## If results stop updating

Open **Actions** and click the latest run. The last line of "Fetch results" says why it stopped. The previous `season.json` stays in place, so the TV keeps working.

- **Refused the key:** replace the secret with a new key.
- **Unknown club:** a new season has started. Add the promoted clubs to `CLUBS` in `update.py` and to the app.
- **No runs at all:** GitHub pauses scheduled jobs in repositories that have been quiet for about 60 days, such as over the summer. Press **Enable workflow**.

Football data provided by the Football-Data.org API.
