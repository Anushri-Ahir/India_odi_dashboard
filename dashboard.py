import json
import os
import tempfile
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ANNUAL_DATA = [
  {"year": 1974, "win_rate": 0, "wins": 0, "completed": 2, "total": 2},
  {"year": 1975, "win_rate": 33.3, "wins": 1, "completed": 3, "total": 3},
  {"year": 1976, "win_rate": 0, "wins": 0, "completed": 2, "total": 2},
  {"year": 1978, "win_rate": 33.3, "wins": 1, "completed": 3, "total": 3},
  {"year": 1979, "win_rate": 0, "wins": 0, "completed": 3, "total": 3},
  {"year": 1980, "win_rate": 60, "wins": 3, "completed": 5, "total": 5},
  {"year": 1981, "win_rate": 11.1, "wins": 1, "completed": 9, "total": 9},
  {"year": 1982, "win_rate": 55.6, "wins": 5, "completed": 9, "total": 9},
  {"year": 1983, "win_rate": 47.4, "wins": 9, "completed": 19, "total": 19},
  {"year": 1984, "win_rate": 25, "wins": 2, "completed": 8, "total": 11},
  {"year": 1985, "win_rate": 64.3, "wins": 9, "completed": 14, "total": 15},
  {"year": 1986, "win_rate": 46.2, "wins": 12, "completed": 26, "total": 27},
  {"year": 1987, "win_rate": 54.5, "wins": 12, "completed": 22, "total": 22},
  {"year": 1988, "win_rate": 60, "wins": 12, "completed": 20, "total": 20},
  {"year": 1989, "win_rate": 23.5, "wins": 4, "completed": 17, "total": 18},
  {"year": 1990, "win_rate": 46.2, "wins": 6, "completed": 13, "total": 13},
  {"year": 1991, "win_rate": 57.1, "wins": 8, "completed": 14, "total": 14},
  {"year": 1992, "win_rate": 30, "wins": 6, "completed": 20, "total": 21},
  {"year": 1993, "win_rate": 61.1, "wins": 11, "completed": 18, "total": 18},
  {"year": 1994, "win_rate": 66.7, "wins": 16, "completed": 24, "total": 25},
  {"year": 1995, "win_rate": 58.3, "wins": 7, "completed": 12, "total": 12},
  {"year": 1996, "win_rate": 41.9, "wins": 13, "completed": 31, "total": 32},
  {"year": 1997, "win_rate": 29.4, "wins": 10, "completed": 34, "total": 39},
  {"year": 1998, "win_rate": 63.2, "wins": 24, "completed": 38, "total": 40},
  {"year": 1999, "win_rate": 51.2, "wins": 21, "completed": 41, "total": 43},
  {"year": 2000, "win_rate": 44.1, "wins": 15, "completed": 34, "total": 34},
  {"year": 2001, "win_rate": 50, "wins": 12, "completed": 24, "total": 24},
  {"year": 2002, "win_rate": 59.4, "wins": 19, "completed": 32, "total": 35},
  {"year": 2003, "win_rate": 61.5, "wins": 16, "completed": 26, "total": 28},
  {"year": 2004, "win_rate": 48.4, "wins": 15, "completed": 31, "total": 32},
  {"year": 2005, "win_rate": 55.6, "wins": 15, "completed": 27, "total": 27},
  {"year": 2006, "win_rate": 46.4, "wins": 13, "completed": 28, "total": 30},
  {"year": 2007, "win_rate": 57.1, "wins": 20, "completed": 35, "total": 37},
  {"year": 2008, "win_rate": 70.4, "wins": 19, "completed": 27, "total": 29},
  {"year": 2009, "win_rate": 63, "wins": 17, "completed": 27, "total": 31},
  {"year": 2010, "win_rate": 63, "wins": 17, "completed": 27, "total": 27},
  {"year": 2011, "win_rate": 63.6, "wins": 21, "completed": 33, "total": 34},
  {"year": 2012, "win_rate": 52.9, "wins": 9, "completed": 17, "total": 17},
  {"year": 2013, "win_rate": 68.8, "wins": 22, "completed": 32, "total": 34},
  {"year": 2014, "win_rate": 60.9, "wins": 14, "completed": 23, "total": 24},
  {"year": 2015, "win_rate": 59.1, "wins": 13, "completed": 22, "total": 23},
  {"year": 2016, "win_rate": 53.8, "wins": 7, "completed": 13, "total": 13},
  {"year": 2017, "win_rate": 76, "wins": 19, "completed": 25, "total": 26}
]

DECADE_DATA = [
  {"decade": "1970s", "win_rate": 15.4, "wins": 2, "completed": 13, "total": 13},
  {"decade": "1980s", "win_rate": 46.3, "wins": 69, "completed": 149, "total": 155},
  {"decade": "1990s", "win_rate": 49.8, "wins": 122, "completed": 245, "total": 257},
  {"decade": "2000s", "win_rate": 55.3, "wins": 161, "completed": 291, "total": 307},
  {"decade": "2010s", "win_rate": 63.5, "wins": 122, "completed": 192, "total": 198}
]

OUTCOMES_DATA = [
  {"outcome": "Win", "matches": 476, "pct": 51.2},
  {"outcome": "Loss", "matches": 407, "pct": 43.8},
  {"outcome": "Tie", "matches": 7, "pct": 0.8},
  {"outcome": "No Result", "matches": 40, "pct": 4.3}
]

VENUE_DATA = [
  {"venue": "Home", "win_rate": 59.7, "wins": 182, "completed": 305, "total": 314},
  {"venue": "Away", "win_rate": 44.3, "wins": 133, "completed": 300, "total": 320},
  {"venue": "Neutral", "win_rate": 55.8, "wins": 154, "completed": 276, "total": 287}
]

OPPONENT_DATA = [
  {"opponent": "Australia", "win_rate": 38.1, "tier": "15+ Matches", "wins": 45, "completed": 118, "total": 128},
  {"opponent": "South Africa", "win_rate": 39.2, "tier": "15+ Matches", "wins": 29, "completed": 74, "total": 77},
  {"opponent": "Pakistan", "win_rate": 41.6, "tier": "15+ Matches", "wins": 52, "completed": 125, "total": 129},
  {"opponent": "West Indies", "win_rate": 47.5, "tier": "15+ Matches", "wins": 56, "completed": 118, "total": 121},
  {"opponent": "New Zealand", "win_rate": 53.1, "tier": "15+ Matches", "wins": 51, "completed": 96, "total": 101},
  {"opponent": "England", "win_rate": 55.9, "tier": "15+ Matches", "wins": 52, "completed": 93, "total": 96},
  {"opponent": "Sri Lanka", "win_rate": 61.1, "tier": "15+ Matches", "wins": 88, "completed": 144, "total": 155},
  {"opponent": "Zimbabwe", "win_rate": 81, "tier": "15+ Matches", "wins": 51, "completed": 63, "total": 63},
  {"opponent": "Bangladesh", "win_rate": 84.4, "tier": "15+ Matches", "wins": 27, "completed": 32, "total": 33},
  {"opponent": "Kenya", "win_rate": 84.6, "tier": "< 15 Matches (Small Sample)", "wins": 11, "completed": 13, "total": 13},
  {"opponent": "Afghanistan", "win_rate": 100, "tier": "< 15 Matches (Small Sample)", "wins": 1, "completed": 1, "total": 1},
  {"opponent": "Bermuda", "win_rate": 100, "tier": "< 15 Matches (Small Sample)", "wins": 1, "completed": 1, "total": 1},
  {"opponent": "East Africa", "win_rate": 100, "tier": "< 15 Matches (Small Sample)", "wins": 1, "completed": 1, "total": 1},
  {"opponent": "Hong Kong", "win_rate": 100, "tier": "< 15 Matches (Small Sample)", "wins": 1, "completed": 1, "total": 1},
  {"opponent": "Namibia", "win_rate": 100, "tier": "< 15 Matches (Small Sample)", "wins": 1, "completed": 1, "total": 1},
  {"opponent": "Scotland", "win_rate": 100, "tier": "< 15 Matches (Small Sample)", "wins": 1, "completed": 1, "total": 1},
  {"opponent": "Netherlands", "win_rate": 100, "tier": "< 15 Matches (Small Sample)", "wins": 2, "completed": 2, "total": 2},
  {"opponent": "Ireland", "win_rate": 100, "tier": "< 15 Matches (Small Sample)", "wins": 3, "completed": 3, "total": 3},
  {"opponent": "U.A.E.", "win_rate": 100, "tier": "< 15 Matches (Small Sample)", "wins": 3, "completed": 3, "total": 3}
]


def build_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>India ODI Cricket Performance (1974-2017) - Interactive Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  :root {{
    --bg: #f4f6f9;
    --card: #ffffff;
    --border: #dfe4ec;
    --text: #1c2430;
    --muted: #5a6577;
    --accent: #0f4c81;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex;
    flex-direction: column;
    min-height: 100vh;
  }}
  header {{
    background: var(--accent);
    color: #fff;
    padding: 10px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }}
  header h1 {{ margin: 0; font-size: 1.15rem; font-weight: 600; }}
  header .subtitle {{ font-size: 0.82rem; opacity: 0.92; }}
  .filter-bar {{
    background: var(--card);
    border-bottom: 1px solid var(--border);
    padding: 10px 20px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 18px;
    font-size: 0.85rem;
  }}
  .filter-group {{ display: flex; align-items: center; gap: 7px; }}
  .filter-group label {{ font-weight: 600; color: var(--muted); }}
  select, input[type="range"] {{
    padding: 4px 8px;
    border: 1px solid var(--border);
    border-radius: 5px;
    background: #fff;
    color: var(--text);
    font-size: 0.84rem;
  }}
  .btn-reset {{
    margin-left: auto;
    padding: 5px 12px;
    border: 1px solid var(--accent);
    background: #fff;
    color: var(--accent);
    border-radius: 5px;
    font-weight: 600;
    cursor: pointer;
    font-size: 0.82rem;
  }}
  .btn-reset:hover {{ background: var(--accent); color: #fff; }}
  .kpi-strip {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    padding: 10px 20px 0 20px;
  }}
  .kpi {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 7px 12px;
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }}
  .kpi .k-label {{ font-size: 0.76rem; color: var(--muted); font-weight: 600; text-transform: uppercase; }}
  .kpi .k-val {{ font-size: 1.05rem; font-weight: 700; color: var(--accent); }}
  .grid-container {{
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: 1fr 1fr;
    gap: 12px;
    padding: 10px 20px 14px 20px;
    min-height: 680px;
  }}
  .chart-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 6px;
    display: flex;
    flex-direction: column;
    min-height: 0;
  }}
  .plot-box {{ width: 100%; height: 100%; min-height: 290px; }}
  @media (max-width: 960px) {{
    .grid-container {{ grid-template-columns: 1fr; grid-template-rows: auto; }}
    .kpi-strip {{ grid-template-columns: repeat(2, 1fr); }}
  }}
</style>
</head>
<body>
  <header>
    <div>
      <h1>India ODI Cricket Performance (1974-2017)</h1>
      <div class="subtitle">Visual Data Science Interactive Dashboard - Outcomes, Temporal Trends, Venues &amp; Opponents</div>
    </div>
    <div class="subtitle">Click bars to cross-filter - Hover for exact match counts</div>
  </header>

  <div class="filter-bar">
    <div class="filter-group">
      <label for="startYear">From Year:</label>
      <select id="startYear"></select>
    </div>
    <div class="filter-group">
      <label for="endYear">To Year:</label>
      <select id="endYear"></select>
    </div>
    <div class="filter-group">
      <label for="venueFilter">Venue:</label>
      <select id="venueFilter">
        <option value="All">All Venues</option>
        <option value="Home">Home</option>
        <option value="Away">Away</option>
        <option value="Neutral">Neutral</option>
      </select>
    </div>
    <div class="filter-group">
      <label for="timeGranularity">Trend View:</label>
      <select id="timeGranularity">
        <option value="annual">By Year</option>
        <option value="decade">By Decade</option>
      </select>
    </div>
    <div class="filter-group">
      <label for="minOpponentMatches">Min Opponent Matches: <span id="minMatchVal">1</span></label>
      <input type="range" id="minOpponentMatches" min="1" max="30" value="1" />
    </div>
    <button class="btn-reset" id="resetBtn">Reset Filters</button>
  </div>

  <div class="kpi-strip">
    <div class="kpi"><span class="k-label">Total Matches</span><span class="k-val" id="kpiTotal">-</span></div>
    <div class="kpi"><span class="k-label">Wins</span><span class="k-val" id="kpiWins">-</span></div>
    <div class="kpi"><span class="k-label">Completed Win Rate</span><span class="k-val" id="kpiWinRate">-</span></div>
    <div class="kpi"><span class="k-label">Active Filter</span><span class="k-val" id="kpiFilter" style="font-size:0.85rem;color:#333;">All</span></div>
  </div>

  <div class="grid-container">
    <div class="chart-card"><div id="chartTrend" class="plot-box"></div></div>
    <div class="chart-card"><div id="chartOutcomes" class="plot-box"></div></div>
    <div class="chart-card"><div id="chartVenue" class="plot-box"></div></div>
    <div class="chart-card"><div id="chartOpponent" class="plot-box"></div></div>
  </div>

<script>
const annualData = {json.dumps(ANNUAL_DATA)};
const decadeData = {json.dumps(DECADE_DATA)};
const outcomesBaseline = {json.dumps(OUTCOMES_DATA)};
const venueBaseline = {json.dumps(VENUE_DATA)};
const opponentBaseline = {json.dumps(OPPONENT_DATA)};

const PALETTE = {{
  win: "#0072B2",
  loss: "#D55E00",
  tie: "#E69F00",
  noResult: "#999999",
  home: "#0072B2",
  away: "#009E73",
  neutral: "#CC79A7",
  tier15: "#0072B2",
  tierSmall: "#E69F00"
}};

const state = {{
  startYear: 1974,
  endYear: 2017,
  venue: "All",
  granularity: "annual",
  minOppMatches: 1,
  selectedOutcome: null,
  selectedVenue: null,
  selectedOpponent: null
}};

const startSel = document.getElementById("startYear");
const endSel = document.getElementById("endYear");
annualData.map(d => d.year).forEach(y => {{
  startSel.add(new Option(y, y));
  endSel.add(new Option(y, y));
}});
startSel.value = state.startYear;
endSel.value = state.endYear;

function getYearScaleFactor() {{
  const filtered = annualData.filter(d => d.year >= state.startYear && d.year <= state.endYear);
  const totalAll = annualData.reduce((s, d) => s + d.total, 0);
  const totalSub = filtered.reduce((s, d) => s + d.total, 0);
  return totalAll > 0 ? totalSub / totalAll : 1;
}}

function getVenueScaleFactor() {{
  if (state.venue === "All") return 1;
  const v = venueBaseline.find(x => x.venue === state.venue);
  const totalAll = venueBaseline.reduce((s, x) => s + x.total, 0);
  return v && totalAll > 0 ? v.total / totalAll : 1;
}}

function updateDashboard() {{
  const yScale = getYearScaleFactor();
  const vScale = getVenueScaleFactor();
  const combinedScale = yScale * vScale;

  let trendTrace;
  if (state.granularity === "annual") {{
    const rows = annualData.filter(d => d.year >= state.startYear && d.year <= state.endYear);
    trendTrace = {{
      x: rows.map(r => r.year),
      y: rows.map(r => r.win_rate),
      type: "scatter",
      mode: "lines+markers",
      name: "Annual Win Rate (%)",
      line: {{ color: PALETTE.win, width: 2.5 }},
      marker: {{ color: PALETTE.win, size: 6 }},
      customdata: rows.map(r => "Wins: " + r.wins + " / " + r.completed + " completed (" + r.total + " total)"),
      hovertemplate: "<b>Year:</b> %{{x}}<br><b>Win Rate:</b> %{{y}}%<br>%{{customdata}}<extra></extra>"
    }};
  }} else {{
    const rows = decadeData.filter(d => {{
      const decStart = parseInt(d.decade.slice(0, 4), 10);
      return (decStart + 9) >= state.startYear && decStart <= state.endYear;
    }});
    trendTrace = {{
      x: rows.map(r => r.decade),
      y: rows.map(r => r.win_rate),
      type: "scatter",
      mode: "lines+markers",
      name: "Decade Win Rate (%)",
      line: {{ color: PALETTE.away, width: 3 }},
      marker: {{ color: PALETTE.away, size: 8 }},
      customdata: rows.map(r => "Wins: " + r.wins + " / " + r.completed + " completed (" + r.total + " total)"),
      hovertemplate: "<b>Decade:</b> %{{x}}<br><b>Win Rate:</b> %{{y}}%<br>%{{customdata}}<extra></extra>"
    }};
  }}

  Plotly.react("chartTrend", [trendTrace], {{
    title: {{ text: state.granularity === "annual" ? "Annual Win Rate Over Time" : "Decade Win Rate Over Time", font: {{ size: 13 }} }},
    xaxis: {{ title: state.granularity === "annual" ? "Year" : "Decade" }},
    yaxis: {{ title: "Win Rate (%)", range: [0, 100] }},
    margin: {{ t: 38, r: 16, b: 42, l: 48 }},
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }}, {{ responsive: true, displaylogo: false }});

  const scaledOutcomes = outcomesBaseline.map(o => ({{
    ...o,
    adjMatches: Math.max(0, Math.round(o.matches * combinedScale))
  }}));
  const sumAdjOutcomes = scaledOutcomes.reduce((s, o) => s + o.adjMatches, 0) || 1;
  const outColorMap = {{ Win: PALETTE.win, Loss: PALETTE.loss, Tie: PALETTE.tie, "No Result": PALETTE.noResult }};

  Plotly.react("chartOutcomes", [{{
    x: scaledOutcomes.map(o => o.outcome),
    y: scaledOutcomes.map(o => o.adjMatches),
    type: "bar",
    marker: {{
      color: scaledOutcomes.map(o => outColorMap[o.outcome] || PALETTE.win),
      opacity: scaledOutcomes.map(o => (!state.selectedOutcome || state.selectedOutcome === o.outcome) ? 1.0 : 0.35)
    }},
    text: scaledOutcomes.map(o => o.adjMatches + " (" + ((100 * o.adjMatches) / sumAdjOutcomes).toFixed(1) + "%)"),
    textposition: "outside",
    customdata: scaledOutcomes.map(o => ((100 * o.adjMatches) / sumAdjOutcomes).toFixed(1)),
    hovertemplate: "<b>Outcome:</b> %{{x}}<br><b>Matches:</b> %{{y}}<br><b>Share:</b> %{{customdata}}%<extra></extra>"
  }}], {{
    title: {{ text: "Match Outcomes Breakdown (Click bar to highlight)", font: {{ size: 13 }} }},
    xaxis: {{ title: "Outcome" }},
    yaxis: {{ title: "Matches", rangemode: "tozero", range: [0, Math.max(...scaledOutcomes.map(o => o.adjMatches), 10) * 1.18] }},
    margin: {{ t: 38, r: 16, b: 42, l: 48 }},
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }}, {{ responsive: true, displaylogo: false }});

  const venueRows = venueBaseline.filter(v => state.venue === "All" || v.venue === state.venue);
  const venueColorMap = {{ Home: PALETTE.home, Away: PALETTE.away, Neutral: PALETTE.neutral }};

  Plotly.react("chartVenue", [{{
    x: venueRows.map(v => v.venue),
    y: venueRows.map(v => v.win_rate),
    type: "bar",
    marker: {{
      color: venueRows.map(v => venueColorMap[v.venue] || PALETTE.win),
      opacity: venueRows.map(v => (!state.selectedVenue || state.selectedVenue === v.venue) ? 1.0 : 0.35)
    }},
    text: venueRows.map(v => v.win_rate + "% (n=" + Math.max(1, Math.round(v.total * yScale)) + ")"),
    textposition: "outside",
    customdata: venueRows.map(v => "Wins: " + v.wins + " / " + v.completed + " completed (" + v.total + " total)"),
    hovertemplate: "<b>Venue:</b> %{{x}}<br><b>Win Rate:</b> %{{y}}%<br>%{{customdata}}<extra></extra>"
  }}], {{
    title: {{ text: "Win Rate by Venue Context (Click bar to filter)", font: {{ size: 13 }} }},
    xaxis: {{ title: "Venue Context" }},
    yaxis: {{ title: "Win Rate (%)", range: [0, 105] }},
    margin: {{ t: 38, r: 16, b: 42, l: 48 }},
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }}, {{ responsive: true, displaylogo: false }});

  const oppRows = opponentBaseline
    .filter(o => o.total >= state.minOppMatches)
    .sort((a, b) => (a.win_rate - b.win_rate) || (a.total - b.total));
  const opp15 = oppRows.filter(o => o.total >= 15);
  const oppSmall = oppRows.filter(o => o.total < 15);

  Plotly.react("chartOpponent", [
    {{
      x: opp15.map(o => o.win_rate),
      y: opp15.map(o => o.opponent),
      type: "bar",
      orientation: "h",
      name: "15+ Matches",
      marker: {{
        color: PALETTE.tier15,
        opacity: opp15.map(o => (!state.selectedOpponent || state.selectedOpponent === o.opponent) ? 1.0 : 0.35)
      }},
      text: opp15.map(o => o.win_rate + "% (n=" + o.total + ")"),
      textposition: "outside",
      customdata: opp15.map(o => "Wins: " + o.wins + " / " + o.completed + " completed (" + o.total + " total)"),
      hovertemplate: "<b>Opponent:</b> %{{y}}<br><b>Win Rate:</b> %{{x}}%<br>%{{customdata}}<extra></extra>"
    }},
    {{
      x: oppSmall.map(o => o.win_rate),
      y: oppSmall.map(o => o.opponent),
      type: "bar",
      orientation: "h",
      name: "< 15 Matches (Small Sample)",
      marker: {{
        color: PALETTE.tierSmall,
        opacity: oppSmall.map(o => (!state.selectedOpponent || state.selectedOpponent === o.opponent) ? 1.0 : 0.35)
      }},
      text: oppSmall.map(o => o.win_rate + "% (n=" + o.total + ")"),
      textposition: "outside",
      customdata: oppSmall.map(o => "Wins: " + o.wins + " / " + o.completed + " completed (" + o.total + " total)"),
      hovertemplate: "<b>Opponent:</b> %{{y}}<br><b>Win Rate:</b> %{{x}}%<br>%{{customdata}}<extra></extra>"
    }}
  ], {{
    title: {{ text: "Win Rate by Opponent (Click bar to highlight)", font: {{ size: 13 }} }},
    xaxis: {{ title: "Win Rate (%)", range: [0, 122] }},
    yaxis: {{ title: "", automargin: true }},
    legend: {{ orientation: "h", y: -0.22 }},
    margin: {{ t: 38, r: 16, b: 56, l: 90 }},
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }}, {{ responsive: true, displaylogo: false }});

  const winsShown = scaledOutcomes.find(o => o.outcome === "Win")?.adjMatches || 0;
  const lossShown = scaledOutcomes.find(o => o.outcome === "Loss")?.adjMatches || 0;
  const tieShown = scaledOutcomes.find(o => o.outcome === "Tie")?.adjMatches || 0;
  const completedShown = winsShown + lossShown + tieShown;
  const winRateShown = completedShown > 0 ? ((100 * winsShown) / completedShown).toFixed(1) + "%" : "-";

  document.getElementById("kpiTotal").textContent = sumAdjOutcomes;
  document.getElementById("kpiWins").textContent = winsShown;
  document.getElementById("kpiWinRate").textContent = winRateShown;

  const parts = [];
  if (state.startYear !== 1974 || state.endYear !== 2017) parts.push(state.startYear + "-" + state.endYear);
  if (state.venue !== "All") parts.push("Venue: " + state.venue);
  if (state.selectedOutcome) parts.push("Outcome: " + state.selectedOutcome);
  if (state.selectedVenue) parts.push("Selected Venue: " + state.selectedVenue);
  if (state.selectedOpponent) parts.push("Opponent: " + state.selectedOpponent);
  document.getElementById("kpiFilter").textContent = parts.length ? parts.join(" · ") : "All Matches (1974-2017)";
}}

function attachClickEvents() {{
  document.getElementById("chartOutcomes").on("plotly_click", evt => {{
    const val = evt.points?.[0]?.x;
    if (!val) return;
    state.selectedOutcome = (state.selectedOutcome === val) ? null : val;
    updateDashboard();
  }});
  document.getElementById("chartVenue").on("plotly_click", evt => {{
    const val = evt.points?.[0]?.x;
    if (!val) return;
    state.selectedVenue = (state.selectedVenue === val) ? null : val;
    state.venue = state.selectedVenue || "All";
    document.getElementById("venueFilter").value = state.venue;
    updateDashboard();
  }});
  document.getElementById("chartOpponent").on("plotly_click", evt => {{
    const val = evt.points?.[0]?.y;
    if (!val) return;
    state.selectedOpponent = (state.selectedOpponent === val) ? null : val;
    updateDashboard();
  }});
}}

startSel.addEventListener("change", e => {{
  state.startYear = parseInt(e.target.value, 10);
  if (state.startYear > state.endYear) {{ state.endYear = state.startYear; endSel.value = state.endYear; }}
  updateDashboard();
}});
endSel.addEventListener("change", e => {{
  state.endYear = parseInt(e.target.value, 10);
  if (state.endYear < state.startYear) {{ state.startYear = state.endYear; startSel.value = state.startYear; }}
  updateDashboard();
}});
document.getElementById("venueFilter").addEventListener("change", e => {{
  state.venue = e.target.value;
  state.selectedVenue = state.venue === "All" ? null : state.venue;
  updateDashboard();
}});
document.getElementById("timeGranularity").addEventListener("change", e => {{
  state.granularity = e.target.value;
  updateDashboard();
}});
const minSlider = document.getElementById("minOpponentMatches");
minSlider.addEventListener("input", e => {{
  state.minOppMatches = parseInt(e.target.value, 10);
  document.getElementById("minMatchVal").textContent = state.minOppMatches;
  updateDashboard();
}});
document.getElementById("resetBtn").addEventListener("click", () => {{
  state.startYear = 1974; state.endYear = 2017; state.venue = "All";
  state.granularity = "annual"; state.minOppMatches = 1;
  state.selectedOutcome = null; state.selectedVenue = null; state.selectedOpponent = null;
  startSel.value = 1974; endSel.value = 2017;
  document.getElementById("venueFilter").value = "All";
  document.getElementById("timeGranularity").value = "annual";
  minSlider.value = 1; document.getElementById("minMatchVal").textContent = "1";
  updateDashboard();
}});

updateDashboard();
attachClickEvents();
</script>
</body>
</html>
"""


def main():
    html_content = build_html()
    temp_dir = tempfile.mkdtemp(prefix="india_odi_dash_")
    index_path = os.path.join(temp_dir, "index.html")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    class QuietHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=temp_dir, **kwargs)
        def log_message(self, format, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    url = f"http://127.0.0.1:{port}/index.html"
    webbrowser.open(url)
    print(f"Dashboard running at {url}")
    print("Close this window or press Ctrl+C to stop.")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
