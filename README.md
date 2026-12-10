# Heat and Electricity Demand in Phoenix

How does electricity demand in Phoenix respond to temperature, and what is the right functional form for that relationship? This project models daily demand for the metro area's two utilities, Arizona Public Service (APS) and Salt River Project (SRP), from January 2021 to June 2026.

## Why it matters

Phoenix is the hottest large city in the U.S., and air conditioning is what makes it livable, so electricity demand is a direct measure of how households and firms respond to heat. Demand is also growing quickly as new residents and data centers arrive. Two quantities matter for planning:

- **Daily energy use (MWh)** determines how much electricity must be generated in total, and so drives fuel costs.
- **Daily peak demand (MW)** determines the maximum capacity the grid must be built to supply.

**Primary question:** how does daily electricity consumption respond to temperature?
**Related question:** what does a 115°F day do to peak demand?

## Approach

A scatterplot of demand against the daily high shows demand roughly flat between 50°F and 85°F, then rising steeply. A straight-line model misses that bend, so the preferred specification uses a **cooling-degree regressor**, `regmaxCDD85`: the number of degrees the daily high exceeds 85°F, and zero otherwise.

```
log(energy_mwh) = β0 + β1·regmaxCDD85 + β2·weekend + C(month) + β3·year + u
```

Calendar controls separate the heat effect from patterns that move with it: hot months are also school-vacation months, weekends differ from weekdays, and demand grows from year to year. The peak-demand model adds a second regressor, `regmaxCDD115`, for degrees above 115°F.

### Sensitivity tests

| Test | Result |
|---|---|
| Average vs. maximum temperature, indicator vs. regressor | The maximum-temperature regressor (`regmaxCDD85`) gives the strongest t-statistic with almost no loss of fit |
| Month × temperature interaction | Raises R² only from 0.924 to 0.928 and makes the temperature estimate less precise |
| APS and SRP separately, or SRP as an indicator | Slightly different responses (1.39% vs. 1.56% per °F), statistically but not economically significant |
| Utility fixed effects | No meaningful change in fit or precision |

## Results

**Daily energy use**

| | Naive OLS (`tmax_f` only) | Preferred OLS |
|---|---|---|
| Temperature coefficient | 0.0123 | **0.0148** |
| t-statistic | 85.66 | 64.92 |
| 95% CI | [0.012, 0.013] | [0.014, 0.015] |
| R² | 0.647 | **0.924** |

Above 85°F, **each additional 1°F raises daily electricity use by about 1.48%**, holding weekend, month and year constant (p < 0.001). Holding weather constant, demand also grows by about 4% a year.

**Peak demand**

Above 115°F, each additional 1°F is associated with about a **1.47% decrease** in peak demand (coefficient −0.0147, p = 0.002, CI [−0.024, −0.006], R² = 0.924). A naive specification finds no significant effect. One possible explanation: at extreme temperatures air conditioners are already at their limit, people avoid high-load appliances such as ovens, and some residents leave for cooler places.

## Conclusions

- Phoenix electricity demand responds **nonlinearly** to temperature: flat in mild weather, rising steadily above 85°F.
- Hotter days raise total generation needs, but extreme heat above 115°F does not push peak demand higher, so heat alone is not what drives the grid's capacity requirement.
- Calendar controls are essential, because temperature is correlated with seasons, school vacations, weekends and long-run demand growth.

## Limitations

- **Short time span.** January 2021 to June 2026 limits the study of long-run changes in demand and heat sensitivity.
- **One weather station.** Phoenix Sky Harbor temperatures may not represent every part of APS's and SRP's service areas.
- **Other weather factors.** Humidity, cloud cover, solar radiation and the previous days' temperatures are not included.
- **Few extreme days.** Only 47 days reach 115°F, which limits the precision of the peak-demand estimate.

## Files

| File | Contents |
|---|---|
| `Energy_Temp_Code.py` | Builds the regressors, fits the naive and preferred models for energy and peak demand, runs the sensitivity tests, and draws the scatterplots |
| `phoenix_heat_power.csv` | Daily panel, January 2021 to June 2026, for AZPS and SRP (4,014 rows; see below) |

| Column | Definition |
|---|---|
| `utility` | AZPS or SRP |
| `date`, `year`, `month`, `weekend` | Calendar fields (`weekend` = Saturday or Sunday) |
| `energy_mwh` | Total electricity demand that day (MWh) |
| `peak_mw` | Highest hourly demand that day (MW) |
| `tmax_f`, `tmin_f` | Daily high and low at Phoenix Sky Harbor (°F) |

## Running it

```bash
pip install numpy pandas statsmodels matplotlib seaborn linearmodels
python Energy_Temp_Code.py
```

Run it from the folder holding `phoenix_heat_power.csv`. The script prints each model's summary, then shows the scatterplots.

## Data sources and credit

Both sources are public:

- **Electricity demand:** U.S. Energy Information Administration, [Hourly Electric Grid Monitor](https://www.eia.gov/electricity/gridmonitor/). Hourly demand for the AZPS and SRP balancing areas, aggregated to daily totals and peaks. Days with fewer than 20 reported hours were dropped.
- **Temperature:** NOAA National Centers for Environmental Information ([ncei.noaa.gov](https://www.ncei.noaa.gov/)), daily summaries for Phoenix Sky Harbor International Airport.

The dataset was assembled from these sources by a data-pull script provided with the course assignment, which is not included here.

## Authors

Aaron C. Bridges, Matthew J. Devereux, Ahmad N. Faqih and Raghad Alotaibi.

This is a group project, shared here with the agreement of every author. Each author's LinkedIn profile is linked from their name on the first slide of the project presentation, which is available on [Aaron C. Bridges's portfolio](https://aaroncbridges195.github.io/).
