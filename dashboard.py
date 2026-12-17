import csv
import json
import os
import re
import sys
import tempfile
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

GROUND_COUNTRY = {
    # India
    "Kolkata": "India", "Bengaluru": "India", "Delhi": "India", "Mumbai": "India",
    "Nagpur": "India", "Ahmedabad": "India", "Cuttack": "India", "Mohali": "India",
    "Kanpur": "India", "Hyderabad (Deccan)": "India", "Rajkot": "India", "Jaipur": "India",
    "Indore": "India", "Vadodara": "India", "Chennai": "India", "Pune": "India",
    "Gwalior": "India", "Guwahati": "India", "Visakhapatnam": "India", "Kochi": "India",
    "Jamshedpur": "India", "Faridabad": "India", "Margao": "India", "Ranchi": "India",
    "Chandigarh": "India", "Dharamsala": "India", "Jodhpur": "India", "Srinagar": "India",
    "New Delhi": "India", "Amritsar": "India", "Thiruvananthapuram": "India",
    "Jalandhar": "India", "Mumbai (BS)": "India", "Vijayawada": "India",
    # Australia
    "Melbourne": "Australia", "Sydney": "Australia", "Brisbane": "Australia",
    "Perth": "Australia", "Adelaide": "Australia", "Hobart": "Australia",
    "Canberra": "Australia", "Mackay": "Australia", "Launceston": "Australia",
    # England & Wales
    "The Oval": "England", "Birmingham": "England", "Leeds": "England",
    "Manchester": "England", "Lord's": "England", "Nottingham": "England",
    "Cardiff": "Wales", "Southampton": "England", "Bristol": "England",
    "Chester-le-Street": "England", "Leicester": "England", "Hove": "England",
    "Chelmsford": "England", "Taunton": "England", "Tunbridge Wells": "England",
    # Sri Lanka
    "Colombo (RPS)": "Sri Lanka", "Dambulla": "Sri Lanka", "Colombo (SSC)": "Sri Lanka",
    "Pallekele": "Sri Lanka", "Colombo (PSS)": "Sri Lanka", "Hambantota": "Sri Lanka",
    "Moratuwa": "Sri Lanka", "Galle": "Sri Lanka",
    # Bangladesh
    "Dhaka": "Bangladesh", "Fatullah": "Bangladesh", "Chittagong": "Bangladesh",
    # Pakistan
    "Karachi": "Pakistan", "Lahore": "Pakistan", "Rawalpindi": "Pakistan",
    "Multan": "Pakistan", "Gujranwala": "Pakistan", "Sialkot": "Pakistan",
    "Quetta": "Pakistan", "Peshawar": "Pakistan", "Sahiwal": "Pakistan",
    "Hyderabad (Sind)": "Pakistan",
    # West Indies
    "Port of Spain": "West Indies", "Kingston": "West Indies", "North Sound": "West Indies",
    "Gros Islet": "West Indies", "Bridgetown": "West Indies", "Basseterre": "West Indies",
    "Albion": "West Indies", "St George's": "West Indies", "Kingstown": "West Indies",
    "Georgetown": "West Indies", "St John's": "West Indies",
    # South Africa
    "Centurion": "South Africa", "Durban": "South Africa", "Johannesburg": "South Africa",
    "Port Elizabeth": "South Africa", "Cape Town": "South Africa", "Bloemfontein": "South Africa",
    "East London": "South Africa", "Paarl": "South Africa", "Benoni": "South Africa",
    "Pietermaritzburg": "South Africa",
    # New Zealand
    "Hamilton": "New Zealand", "Auckland": "New Zealand", "Wellington": "New Zealand",
    "Christchurch": "New Zealand", "Napier": "New Zealand", "Dunedin": "New Zealand",
    "Queenstown": "New Zealand", "Taupo": "New Zealand",
    # Zimbabwe
    "Harare": "Zimbabwe", "Bulawayo": "Zimbabwe",
    # Kenya & UAE & Neutral hosts
    "Nairobi (Gym)": "Kenya",
    "Sharjah": "UAE", "Abu Dhabi": "UAE",
    "Toronto": "Canada", "Singapore": "Singapore", "Belfast": "Ireland",
    "Kuala Lumpur": "Malaysia", "Glasgow": "Scotland", "Amstelveen": "Netherlands",
}


def resolve_csv_path(filename: str = "originalDataset.csv") -> str:
    candidates = []
    if hasattr(sys, "_MEIPASS"):
        candidates.append(os.path.join(sys._MEIPASS, filename))
    candidates.append(os.path.join(os.getcwd(), filename))
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(script_dir, filename))
    candidates.append(os.path.join(os.path.dirname(script_dir), filename))

    for path in candidates:
        if path and os.path.isfile(path):
            return path
    raise FileNotFoundError(f"Could not find {filename}. Checked: {candidates}")


def classify_venue(ground: str, opponent: str) -> str:
    g = (ground or "").strip()
    host = GROUND_COUNTRY.get(g)
    if host == "India":
        return "Home"
    if host == opponent or (host == "Wales" and opponent == "England"):
        return "Away"
    return "Neutral"


def classify_outcome(winner_raw: str) -> str:
    w = (winner_raw or "").strip()
    w_lower = w.lower()
    if w == "India":
        return "Win"
    if "no result" in w_lower:
        return "No Result"
    if "tied" in w_lower or w_lower == "tie":
        return "Tie"
    return "Loss"


def extract_year(date_str: str):
    match = re.search(r"\b(19\d\d|20\d\d)\b", str(date_str or ""))
    return int(match.group(1)) if match else None


def load_india_matches(csv_path: str) -> list:
    matches = []
    with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            team1 = (row.get("Team 1") or "").strip()
            team2 = (row.get("Team 2") or "").strip()
            if team1 != "India" and team2 != "India":
                continue

            year = extract_year(row.get("Match Date", ""))
            if year is None:
                continue

            opponent = team2 if team1 == "India" else team1
            ground = (row.get("Ground") or "").strip()
            venue = classify_venue(ground, opponent)
            outcome = classify_outcome(row.get("Winner", ""))
            margin = (row.get("Margin") or "").strip() or "N/A"
            scorecard = (row.get("Scorecard") or "").strip()
            match_date = (row.get("Match Date") or "").strip()

            matches.append({
                "scorecard": scorecard,
                "year": year,
                "decade": f"{(year // 10) * 10}s",
                "opponent": opponent,
                "ground": ground,
                "venue": venue,
                "outcome": outcome,
                "margin": margin,
                "date": match_date,
            })
    return matches


def build_html(matches: list) -> str:
    matches_json = json.dumps(matches)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>India ODI Cricket Performance - Interactive Dashboard</title>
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
    min-height: 700px;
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
  .plot-box {{ width: 100%; height: 100%; min-height: 300px; }}
  @media (max-width: 960px) {{
    .grid-container {{ grid-template-columns: 1fr; grid-template-rows: auto; }}
    .kpi-strip {{ grid-template-columns: repeat(2, 1fr); }}
  }}
</style>
</head>
<body>
  <header>
    <div>
      <h1>India ODI Cricket Performance</h1>
      <div class="subtitle">Visual Data Science Interactive Dashboard &mdash; Outcomes, Temporal Trends, Venues &amp; Opponents (from originalDataset.csv)</div>
    </div>
    <div class="subtitle">Click bars to cross-filter &mdash; Hover for exact match counts</div>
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
const ALL_MATCHES = {matches_json};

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

const years = Array.from(new Set(ALL_MATCHES.map(m => m.year))).sort((a, b) => a - b);
const minYear = years.length ? years[0] : 1974;
const maxYear = years.length ? years[years.length - 1] : 2017;

const state = {{
  startYear: minYear,
  endYear: maxYear,
  venue: "All",
  granularity: "annual",
  minOppMatches: 1,
  selectedOutcome: null,
  selectedVenue: null,
  selectedOpponent: null
}};

const startSel = document.getElementById("startYear");
const endSel = document.getElementById("endYear");
years.forEach(y => {{
  startSel.add(new Option(y, y));
  endSel.add(new Option(y, y));
}});
startSel.value = state.startYear;
endSel.value = state.endYear;

function calcWinRate(rows) {{
  const wins = rows.filter(r => r.outcome === "Win").length;
  const losses = rows.filter(r => r.outcome === "Loss").length;
  const ties = rows.filter(r => r.outcome === "Tie").length;
  const completed = wins + losses + ties;
  const winRate = completed > 0 ? Number(((100 * wins) / completed).toFixed(1)) : 0;
  return {{ wins, completed, total: rows.length, winRate }};
}}

function getFilteredMatches(ignoreOutcome = false, ignoreVenue = false, ignoreOpponent = false) {{
  return ALL_MATCHES.filter(m => {{
    if (m.year < state.startYear || m.year > state.endYear) return false;
    const activeVenue = ignoreVenue ? "All" : (state.selectedVenue || state.venue);
    if (activeVenue !== "All" && m.venue !== activeVenue) return false;
    if (!ignoreOutcome && state.selectedOutcome && m.outcome !== state.selectedOutcome) return false;
    if (!ignoreOpponent && state.selectedOpponent && m.opponent !== state.selectedOpponent) return false;
    return true;
  }});
}}

function updateDashboard() {{
  const trendBase = getFilteredMatches(false, false, false);
  const outcomeBase = getFilteredMatches(true, false, false);
  const venueBase = getFilteredMatches(false, true, false);
  const oppBase = getFilteredMatches(false, false, true);
  const activeRows = getFilteredMatches(false, false, false);

  // 1. Trend chart (Annual or Decade)
  let trendTrace;
  if (state.granularity === "annual") {{
    const activeYears = Array.from(new Set(trendBase.map(m => m.year))).sort((a, b) => a - b);
    const rows = activeYears.map(yr => {{
      const stats = calcWinRate(trendBase.filter(m => m.year === yr));
      return {{ label: yr, ...stats }};
    }});
    trendTrace = {{
      x: rows.map(r => r.label),
      y: rows.map(r => r.winRate),
      type: "scatter",
      mode: "lines+markers",
      name: "Annual Win Rate (%)",
      line: {{ color: PALETTE.win, width: 2.5 }},
      marker: {{ color: PALETTE.win, size: 6 }},
      customdata: rows.map(r => "Wins: " + r.wins + " / " + r.completed + " completed (" + r.total + " total)"),
      hovertemplate: "<b>Year:</b> %{{x}}<br><b>Win Rate:</b> %{{y}}%<br>%{{customdata}}<extra></extra>"
    }};
  }} else {{
    const activeDecades = Array.from(new Set(trendBase.map(m => m.decade))).sort();
    const rows = activeDecades.map(dec => {{
      const stats = calcWinRate(trendBase.filter(m => m.decade === dec));
      return {{ label: dec, ...stats }};
    }});
    trendTrace = {{
      x: rows.map(r => r.label),
      y: rows.map(r => r.winRate),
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
    margin: {{ t: 38, r: 16, b: 44, l: 48 }},
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }}, {{ responsive: true, displaylogo: false }});

  // 2. Outcomes breakdown
  const outcomeOrder = ["Win", "Loss", "Tie", "No Result"];
  const totalOut = outcomeBase.length || 1;
  const outRows = outcomeOrder.map(label => {{
    const count = outcomeBase.filter(m => m.outcome === label).length;
    const pct = Number(((100 * count) / totalOut).toFixed(1));
    return {{ outcome: label, count, pct }};
  }});
  const outColorMap = {{ Win: PALETTE.win, Loss: PALETTE.loss, Tie: PALETTE.tie, "No Result": PALETTE.noResult }};

  Plotly.react("chartOutcomes", [{{
    x: outRows.map(o => o.outcome),
    y: outRows.map(o => o.count),
    type: "bar",
    marker: {{
      color: outRows.map(o => outColorMap[o.outcome] || PALETTE.win),
      opacity: outRows.map(o => (!state.selectedOutcome || state.selectedOutcome === o.outcome) ? 1.0 : 0.35)
    }},
    text: outRows.map(o => o.count + " (" + o.pct + "%)"),
    textposition: "outside",
    customdata: outRows.map(o => o.pct),
    hovertemplate: "<b>Outcome:</b> %{{x}}<br><b>Matches:</b> %{{y}}<br><b>Share:</b> %{{customdata}}%<extra></extra>"
  }}], {{
    title: {{ text: "Match Outcomes Breakdown (Click bar to highlight)", font: {{ size: 13 }} }},
    xaxis: {{ title: "Outcome" }},
    yaxis: {{ title: "Matches", rangemode: "tozero", range: [0, Math.max(...outRows.map(o => o.count), 10) * 1.18] }},
    margin: {{ t: 38, r: 16, b: 44, l: 48 }},
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }}, {{ responsive: true, displaylogo: false }});

  // 3. Venue win rate
  const venueOrder = ["Home", "Away", "Neutral"];
  const venueColorMap = {{ Home: PALETTE.home, Away: PALETTE.away, Neutral: PALETTE.neutral }};
  const venueRows = venueOrder.map(v => {{
    const stats = calcWinRate(venueBase.filter(m => m.venue === v));
    return {{ venue: v, ...stats }};
  }});

  Plotly.react("chartVenue", [{{
    x: venueRows.map(v => v.venue),
    y: venueRows.map(v => v.winRate),
    type: "bar",
    marker: {{
      color: venueRows.map(v => venueColorMap[v.venue] || PALETTE.win),
      opacity: venueRows.map(v => (!state.selectedVenue || state.selectedVenue === v.venue) ? 1.0 : 0.35)
    }},
    text: venueRows.map(v => v.winRate + "% (n=" + v.total + ")"),
    textposition: "outside",
    customdata: venueRows.map(v => "Wins: " + v.wins + " / " + v.completed + " completed (" + v.total + " total)"),
    hovertemplate: "<b>Venue:</b> %{{x}}<br><b>Win Rate:</b> %{{y}}%<br>%{{customdata}}<extra></extra>"
  }}], {{
    title: {{ text: "Win Rate by Venue Context (Click bar to filter)", font: {{ size: 13 }} }},
    xaxis: {{ title: "Venue Context" }},
    yaxis: {{ title: "Win Rate (%)", range: [0, 108] }},
    margin: {{ t: 38, r: 16, b: 44, l: 48 }},
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }}, {{ responsive: true, displaylogo: false }});

  // 4. Opponent win rate
  const oppNames = Array.from(new Set(oppBase.map(m => m.opponent)));
  const oppStats = oppNames
    .map(name => {{
      const stats = calcWinRate(oppBase.filter(m => m.opponent === name));
      return {{ opponent: name, ...stats }};
    }})
    .filter(o => o.total >= state.minOppMatches)
    .sort((a, b) => (a.winRate - b.winRate) || (a.total - b.total));

  const opp15 = oppStats.filter(o => o.total >= 15);
  const oppSmall = oppStats.filter(o => o.total < 15);

  Plotly.react("chartOpponent", [
    {{
      x: opp15.map(o => o.winRate),
      y: opp15.map(o => o.opponent),
      type: "bar",
      orientation: "h",
      name: "15+ Matches",
      marker: {{
        color: PALETTE.tier15,
        opacity: opp15.map(o => (!state.selectedOpponent || state.selectedOpponent === o.opponent) ? 1.0 : 0.35)
      }},
      text: opp15.map(o => o.winRate + "% (n=" + o.total + ")"),
      textposition: "outside",
      cliponaxis: false,
      customdata: opp15.map(o => "Wins: " + o.wins + " / " + o.completed + " completed (" + o.total + " total)"),
      hovertemplate: "<b>Opponent:</b> %{{y}}<br><b>Win Rate:</b> %{{x}}%<br>%{{customdata}}<extra></extra>"
    }},
    {{
      x: oppSmall.map(o => o.winRate),
      y: oppSmall.map(o => o.opponent),
      type: "bar",
      orientation: "h",
      name: "< 15 Matches (Small Sample)",
      marker: {{
        color: PALETTE.tierSmall,
        opacity: oppSmall.map(o => (!state.selectedOpponent || state.selectedOpponent === o.opponent) ? 1.0 : 0.35)
      }},
      text: oppSmall.map(o => o.winRate + "% (n=" + o.total + ")"),
      textposition: "outside",
      cliponaxis: false,
      customdata: oppSmall.map(o => "Wins: " + o.wins + " / " + o.completed + " completed (" + o.total + " total)"),
      hovertemplate: "<b>Opponent:</b> %{{y}}<br><b>Win Rate:</b> %{{x}}%<br>%{{customdata}}<extra></extra>"
    }}
  ], {{
    title: {{ text: "Win Rate by Opponent (Click bar to highlight)", font: {{ size: 13 }} }},
    xaxis: {{ title: "Win Rate (%)", range: [0, 132] }},
    yaxis: {{ title: "", automargin: true }},
    legend: {{ orientation: "h", y: -0.26, x: 0.5, xanchor: "center" }},
    margin: {{ t: 38, r: 44, b: 68, l: 96 }},
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }}, {{ responsive: true, displaylogo: false }});

  // KPI strip
  const activeStats = calcWinRate(activeRows);
  document.getElementById("kpiTotal").textContent = activeStats.total;
  document.getElementById("kpiWins").textContent = activeStats.wins;
  document.getElementById("kpiWinRate").textContent = activeStats.completed > 0 ? activeStats.winRate + "%" : "-";

  const parts = [];
  if (state.startYear !== minYear || state.endYear !== maxYear) parts.push(state.startYear + "-" + state.endYear);
  if (state.venue !== "All") parts.push("Venue: " + state.venue);
  if (state.selectedOutcome) parts.push("Outcome: " + state.selectedOutcome);
  if (state.selectedVenue) parts.push("Selected Venue: " + state.selectedVenue);
  if (state.selectedOpponent) parts.push("Opponent: " + state.selectedOpponent);
  document.getElementById("kpiFilter").textContent = parts.length ? parts.join(" · ") : `All Matches (${{minYear}}-${{maxYear}})`;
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
  state.startYear = minYear; state.endYear = maxYear; state.venue = "All";
  state.granularity = "annual"; state.minOppMatches = 1;
  state.selectedOutcome = null; state.selectedVenue = null; state.selectedOpponent = null;
  startSel.value = minYear; endSel.value = maxYear;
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
    csv_path = resolve_csv_path("originalDataset.csv")
    matches = load_india_matches(csv_path)
    html_content = build_html(matches)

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
    print(f"Loaded {len(matches)} India ODI matches from: {csv_path}")
    print(f"Dashboard running at {url}")
    print("Close this window or press Ctrl+C to stop.")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()

 
