# US Airline Delays 2015: Tableau Dashboard

A Business Intelligence project built in **Tableau** on the US Department of Transportation's 2015 flight delay and cancellation data. It joins three tables, builds calculated fields, and presents the results in two interactive dashboards that answer one central question:

> **Which airlines, airports and times of day cause the most delays and cancellations, and why?**

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Business Questions](#business-questions)
3. [Dataset](#dataset)
4. [Tools and Skills](#tools-and-skills)
5. [Data Preparation](#data-preparation)
6. [Calculated Fields](#calculated-fields)
7. [Worksheets](#worksheets)
8. [Dashboards](#dashboards)
9. [Key Findings](#key-findings)
10. [Recommendations](#recommendations)
11. [Limitations](#limitations)
12. [How to Open This Project](#how-to-open-this-project)
13. [Repository Structure](#repository-structure)
14. [Author](#author)

---

## Project Overview

The analysis covers a random **8% sample (465,526 flights)** of all 2015 domestic US flights. Across the sample, **79.9%** of flights arrived on time, **18.3%** were delayed and **1.6%** were cancelled.

| Dashboard | Purpose |
|---|---|
| **Airline Performance** | KPIs, on-time rate by airline, monthly trend, causes of delay and causes of cancellation |
| **Airports & Timing** | Delay map, the 15 busiest airports, and delay rate by day of week and hour of day |

---

## Business Questions

1. Which airlines are the most and least punctual?
2. In which months do delays and cancellations peak?
3. What causes delays, and what causes cancellations?
4. Which airports have the highest delay rates?
5. At what days and hours are flights most likely to be delayed?

---

## Dataset

- **Source:** [2015 Flight Delays and Cancellations (Kaggle)](https://www.kaggle.com/datasets/usdot/flight-delays), published by the US DOT Bureau of Transportation Statistics
- **License:** CC0, public domain
- **Full size:** 5,819,079 flights and 31 columns

| File | Contents |
|---|---|
| `flights.csv` | One row per flight: date, scheduled and actual times, delays, cancellation, delay causes |
| `airlines.csv` | 14 airlines, with code and full name |
| `airports.csv` | Airport names, cities, states, latitude and longitude |

**Sample used in this project.** The full `flights.csv` is about half a gigabyte, which is too big for GitHub (100 MB limit) and slow in Tableau. A random 8% sample was created with [`make_sample.py`](make_sample.py), giving 465,526 flights in `flights_sample.csv`. Rates and averages stay representative, but **raw counts are about 8% of the true totals**.

---

## Tools and Skills

- **Tableau Desktop Public Edition**: worksheets, dashboards, dashboard actions, tooltips
- **Data joins**: three tables linked in Tableau, with the airports table joined twice (origin and destination)
- **Calculated fields**: date construction, status classification, rates
- **Chart types**: bar, line, heatmap, symbol map, Measure Names/Measure Values comparison
- **Python (pandas)**: random sampling of a large CSV in chunks

---

## Data Preparation

| Step | What was done | Why |
|---|---|---|
| Sampling | Kept a random 8% of flights, read in chunks | File too large for GitHub and slow in Tableau |
| Join: airlines | `Flights.AIRLINE` = `Airlines.IATA_CODE` | The flights file holds only the 2-letter airline code |
| Join: origin airport | `ORIGIN_AIRPORT` = `IATA_CODE` | Airport name, city and map position |
| Join: destination airport | `DESTINATION_AIRPORT` = `IATA_CODE` (second copy of the airports table) | Each flight has two airports |
| Field renaming | `Airline Code` (flights) and `Airline Name` (airlines) | Two different fields shared the name "Airline" |
| Data type fix | Converted `Departure Hour` to a dimension | Tableau had summed it as a number |
| Extract | Used a Tableau extract instead of a live connection | Faster for a file of this size |

**Data quality check.** Only **13** sampled flights had an airport code that could not be matched to `airports.csv`. They stay in the airline and timing views and simply do not appear on the map.

![Data source joins](Screenshots/03-data-source-joins.png)

---

## Calculated Fields

```
Flight Date = MAKEDATE([Year], [Month], [Day])

Departure Hour = INT([Scheduled Departure] / 100)

Flight Status =
IF [Cancelled] = 1 THEN "Cancelled"
ELSEIF [Diverted] = 1 THEN "Diverted"
ELSEIF ISNULL([Arrival Delay]) THEN "Unknown"
ELSEIF [Arrival Delay] >= 15 THEN "Delayed"
ELSE "On Time"
END

Cancellation Cause =
CASE [Cancellation Reason]
WHEN "A" THEN "Airline/Carrier"
WHEN "B" THEN "Weather"
WHEN "C" THEN "National Air System"
WHEN "D" THEN "Security"
END

On-Time Rate = SUM(IF [Flight Status] = "On Time" THEN 1 ELSE 0 END) / COUNT([Flight Status])

Delay Rate = SUM(IF [Flight Status] = "Delayed" THEN 1 ELSE 0 END) / COUNT([Flight Status])

Cancellation Rate = SUM([Cancelled]) / COUNT([Flight Status])

Flights in Sample = COUNT([Flight Number])
```

> A flight counts as **delayed** when it arrives 15 or more minutes after schedule, the US DOT's standard definition. Cancelled and diverted flights are classified first, because they have no arrival delay.

---

## Worksheets

| Worksheet | Chart | Question answered |
|---|---|---|
| KPIs | Four headline numbers | How did the year go overall? |
| Airline Performance | Bar chart, sorted | Which airlines are most punctual? |
| Monthly Trend | Two line charts | When do delays and cancellations peak? |
| Delay Causes | Bar chart (Measure Names / Measure Values) | What causes delay minutes? |
| Cancellation Causes | Bar chart | Why are flights cancelled? |
| Airport Map | Symbol map, sized by flights and coloured by delay rate | Where are delays concentrated? |
| Busiest Airports | Bar chart, top 15 | Do the biggest airports have the worst delays? |
| Day and Hour Heatmap | Heatmap | Which day and hour combinations are worst? |

---

## Dashboards

### 1. Airline Performance

![Airline Performance dashboard](Screenshots/01-airline-performance-dashboard.png)

### 2. Airports & Timing

![Airports and Timing dashboard](Screenshots/02-airports-timing-dashboard.png)

**Interactivity:** clicking an airline, airport or map point filters the other charts, tooltips show the exact rate and flight count, and buttons navigate between the dashboards.

---

## Key Findings

1. **Overall performance:** 79.9% of flights arrived on time, 18.3% were delayed and 1.6% were cancelled.
2. **Hawaiian Airlines is the most punctual** (about 88% on-time arrivals) and **Spirit Airlines the least** (about 69%).
3. **Delays peak in June** (23.1% of flights), when summer thunderstorms and peak travel combine.
4. **Cancellations peak in February** (4.7% of flights), the worst winter-weather month.
5. **Late-arriving aircraft cause the most delay minutes (40%)**, ahead of airline problems (32%) and the national air system (23%). Weather accounts for about 5% and security for 0.1%.
6. **Weather is the leading cause of cancellations (55%)**, ahead of airline issues (28%) and the national air system (17%).
7. **Delays build through the day.** About 7% to 9% of flights are delayed at 5 am, rising to roughly 21% to 29% between 6 pm and 9 pm. This fits the delay-cause finding, because one late flight delays the next flight on the same plane.
8. **Thursday at 19:00 is the worst slot** (29.1% of flights delayed). Saturday is the calmest day.
9. **Chicago O'Hare has the highest delay rate of the 15 busiest airports** (about 23%) and **Seattle-Tacoma the lowest** (about 16%). The busiest hubs are not always the worst: Atlanta is among the lowest.

---

## Recommendations

1. **Buffer the schedule against cascading delays.** Late aircraft is the largest delay cause, so adding slack between flights flown by the same plane would limit the knock-on effect.
2. **Aim to run critical flights earlier in the day.** Delay rates are lowest in the morning and climb steadily into the evening.
3. **Prepare for peak months.** Extra staffing and spare aircraft in June, and winter-weather plans for February, address the two worst months.
4. **Learn from the best performers.** Compare Hawaiian, Alaska and Delta operations with the lowest-ranked carriers to find the practices that make the difference.
5. **Give extra attention to the worst airports,** such as Chicago O'Hare, Denver and Dallas/Fort Worth, with better gate management and de-icing and storm procedures.
6. **For passengers:** book morning flights and avoid Thursday and Sunday evenings when possible.

---

## Limitations

- **Sample data.** The analysis uses a random 8% sample (465,526 flights). Rates and averages are reliable, but raw counts are about 8% of the real totals.
- **One year only.** The data covers 2015, so trends over several years cannot be assessed.
- **The "weather" delay category is narrow.** The DOT counts only extreme weather there, and milder weather is recorded under the national air system. Weather is therefore likely understated in the delay chart, while the cancellation chart, which has no such split, shows its larger role.
- **Delay causes are recorded only for flights that arrived 15 or more minutes late,** so the delay-cause chart describes serious delays, not minor ones.
- **Early-morning hours are excluded** from the day and hour view (hours 0 to 4), because too few flights depart then to give reliable rates.
- **Small airports are excluded from the map** (fewer than 300 sampled flights), to avoid misleading rates from tiny samples.
- **Correlation, not causation.** The charts show where and when delays occur, but cannot prove why.

---

## How to Open This Project

1. Install the free [Tableau Public Desktop](https://public.tableau.com/) application (Tableau Desktop also works).
2. Clone or download this repository.
3. In Tableau, choose **File → Open** and select `dashboard/airline_delays.twbx`. The data is packaged inside the workbook.
4. To rebuild the sample from the full dataset, download `flights.csv` from Kaggle and run `python make_sample.py` in the same folder.

---

## Repository Structure

```
airline-delays-analysis-tableau/
├── README.md
├── make_sample.py          # creates the 8% sample from the full flights.csv
├── data/
│   ├── flights_sample.csv
│   ├── airlines.csv
│   └── airports.csv
├── dashboard/
│   └── airline_delays.twbx
└── screenshots/
```

---

## Author

**Your Name**
[GitHub](https://github.com/TanishqVarpe) · [LinkedIn](https://www.linkedin.com/in/tanishq-varpe/)

*Built as part of a Business Intelligence course mini-project series.*
