# Teammate Scout — FIBA (demo on Spain)

## Notes
- Built with Claude!
- Have omitted the data + prep_data.py from the repo

A scouting tool for national-team players, built for short international camps where
you share the floor with teammates you've barely practiced with. Everything is a real
count from the play-by-play — no ratings, no percentile abstractions.

The demo runs on **Spain's men's team**, which has the deepest sample in this FIBA
dataset (724 tracked shots; ~13 players with a full individual sample). To rebuild for
any country, change `TEAM` in `prep_data.py` and rerun.

## Views
**Roster overview** — the whole roster at a glance: games, tracked shots, core
averages, shot lean, and a *data-depth* flag (Full / Partial / Minimal / None). On a
camp roster full of new players this is where the scouting gaps show — you see instantly
who you have real intel on and who's a blank slate.

**Player card** (per teammate):
- **On-ball %** (in the stat strip) — how much of the team's ball-in-hand actions (shots,
  trips to the line, turnovers, assists) a player runs while on the floor, adjusted for
  minutes. ~20% is an even 1-of-5 share; high means the offense runs through them, low means
  you play off them. The quick read on whose team it is and where you fit.
- **Where you can help** — the flip side of strengths: soft spots read from the data
  (cold from three, can't finish inside, loose with the ball, shaky at the line, foul-prone,
  one-dimensional) reframed as a teammate's job — space the floor, be the outlet, crash for
  the dump-off, draw the late foul. Under-flags rather than over-flags.
- **Where they score** — court map with made-shot bubbles (they cluster where a player
  scores) and missed shots as yellow rings, their densest spot (the "pocket"), and
  unused perimeter zones.
- **Where their shots come from** — share by zone with made/attempted and FG%.
- **How they create their shot** — self-created vs. off-a-pass, with who sets them up.
- **Second chances on their misses** — how many the offense recovered, and who cleaned up.
- **What they create for teammates** — an *assist map*: each dot is where a teammate
  scored off their pass (rim / three / mid), plus who they feed most.
- **Getting to the line & giving it away** — free throws drawn, turnovers, and how many
  giveaways were live-ball run-outs.
- **Defensive profile — what it produces & how to cover** —
  - a *block map*: blocks are the one defensive event with a location (placed at the shot
    they rejected, which links cleanly 100% of the time), so you can see whether a player
    anchors the rim or contests on closeouts. Steals and most fouls have no location.
  - *outcomes*, not just counts: how many of their steals led straight to a score, and how
    many blocks their team recovered.
  - ball-pressure, rim-protection and foul-tendency reads.
  (No matchup/coverage tracking in this data, so these are event outcomes and tendencies,
  not literal assignments; box-score defense captures style, not quality.)

## Built for rosters with new players
Many national-team players have little or no international data yet. The tool leans into
that rather than hiding it: the overview flags unseen players, and their card falls back
to box-score averages with a clear "brand-new teammate" banner instead of breaking.


## Deliberately left out (sample too thin)
- **Situational / clutch splits** — a typical player has a handful of 4th-quarter shots;
  a per-player clutch view would be noise.
- **Personalization ("fit to my role")** — needs more data than a few camp games provide.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
