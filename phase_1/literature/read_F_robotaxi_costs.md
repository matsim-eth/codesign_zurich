Status: done (11 Dec 2026). Entry 1 (Bösch et al. 2018, working paper, read in full); entry 2 (Hörl et al. 2021, journal
version, read in part: costs, prices, equilibrium, discussion, conclusion, Appendix B); mapping to C, answer and downloads
written.
- Checked by the main session (11 Dec 2026): Hörl's Eq. 1 and unit costs (p. 5, rendered); Bösch's Tables 1–3, App. B.2,
  B.4 and D (p. 47, rendered) and the price formula (p. 11); the rebuild per vehicle type, which reproduces App. D
  (0.482 against 0.48 CHF/vkm for the midsize) and the table in *Mapping*. The exact match 0.098 = 35,000 × 1.2 × 0.7 /
  300,000 holds. Not checked: the values read from Figs. 5–6 and the 8–9 % gap of Hörl's plotted fares.
- Decision (Lorenzo, 11 Dec 2026): C rebuilt from Bösch et al. per vehicle type (cost per vehicle-day, per vehicle-km and
  per ride); revenue counted net of VAT; the tax T may hold a fixed fee or a fee per vehicle. Recorded in
  `phase_1/spec.tex`, section *Robotaxi behaviour and costs*, and in `phase_1/scoping.tex`, *Money flows*. The spec adds
  the interest (annuity at 1.5 % over 3 years, spread over 300,000 km: 0.001–0.006 CHF/vkm) to c_km, which the table in
  *Mapping* leaves out. Becker et al. 2020 was not downloaded; it remains a lead for later prices.

# Reading record F: the operating costs of a robotaxi service

- Question: which form of the operator's operating cost C, and which values, does the literature on automated taxis
  give? Which run outputs are needed to compute it?
- Decision it informs (`phase_1/scoping.tex`, *Knobs*, *Money flows*; *Metrics*, *Money flows as metrics*): the form
  of C(x_O, r) and the values of its parameters (Jira task *Robotaxi behaviour and costs*). The template's example form
  is "a cost per vehicle plus a cost per vehicle-km".
- Rules of this record: each fact has its location in the source; each work has its evidence basis
  ("read in full", "read in part (sections ...)", "not read"); quotes are under 15 words.

## Works chosen

| Work | Why (one line) | Basis in this record |
|---|---|---|
| 1. Bösch, Becker, Becker, Axhausen 2018 | A bottom-up cost model of automated taxis and other services, for Swiss prices and the Zurich region | read in full (working paper) |
| 2. Hörl, Becker, Axhausen 2021 | Bösch's costs turned into a three-term fleet cost and a cost-covering fare, in a MATSim (eqasim) simulation of Zurich | read in part (journal version): costs, prices, equilibrium, discussion; not the choice model or the system impact |

## Entries

### 1. Bösch et al. 2018: cost-based analysis of autonomous mobility services

**Bibliographic data.** Patrick M. Bösch, Felix Becker, Henrik Becker, Kay W. Axhausen, *Cost-based Analysis of
Autonomous Mobility Services*, Working paper 1225, Institute for Transport Planning and Systems (IVT), ETH Zurich, August
2017 (title page; preferred citation, p. i). ETH Research Collection, doi:10.3929/ethz-b-000128144, "In Copyright -
Non-Commercial Use Permitted" (cover page). Journal version: Transport Policy 64 (May 2018) 76–91,
doi:10.1016/j.tranpol.2017.09.005 (Crossref record, checked 11 Dec 2026: four authors, title, volume and pages as given).
The working paper thanks the "anonymous reviewers of Transport Policy" (p. 30). Local copy in `data/literature/boesch2018/`
(git-ignored).

**Evidence basis.** Read in full (11 Dec 2026), local PDF of the working paper, 51 PDF pages: the ETH cover page, the title
page, p. i (abstract), pp. 1–48 (text, references, Appendices A–D). The text layer of every page was read. The pages with
tables, formulas and figures were rendered and read as images: pp. 2, 5, 6, 11, 16, 18, 19, 21, 23, 24, 39–42, 44–48.
Printed page n is PDF page n + 3. The paper has no Table 4 (search: no hit). The journal version was not read; locations
are those of the working paper.

**Scope.**
- Three operational models (§2, p. 3): line-based mass transit; taxi, individual or pooled; private car. "Shared" means
  sequential use of a vehicle; "pooled" means simultaneous use (footnote 2, p. 3).
- Four car types (§2.1.1, p. 4): Solo (1 seat, Renault Twizy), Midsize (4 seats, VW Golf), Van (8 seats, VW Multivan),
  Minibus (20 seats, Mercedes-Benz Sprinter). Each with or without electric propulsion and full automation (SAE level 5;
  §1, p. 2; §2.3).
- Use cases for the Zurich region (§3, p. 12): urban (trips under 10 km), regional (under 50 km), overall (under 200 km);
  each split into peak, off-peak and night.
- A bottom-up cost calculation; no simulation. Utilisation values are inputs (§3).

**Cost model** (§2.4, p. 11; the equations are displayed there).
- Cost per vehicle-day: C_vd = (FC_vd + OHC_vd) + (VC_vkm · vkm_tot/d) + (VSC_vh · DT_h/d).
  - FC_vd: fixed cost of the vehicle per day. OHC_vd: overhead of the service provider per day.
  - VC_vkm: variable cost of the vehicle per km. vkm_tot/d = skm + ekm: service km plus empty km per vehicle-day.
  - VSC_vh: variable service cost per hour, "e.g. the driver". DT_h/d: hours on duty per day.
  - FC and VC are sums of cost items, scaled by factors for the technology and for fleet discounts.
- Unit costs: C_vkm = C_vd / vkm_tot/d; C_pkm = C_vd / (passenger-km per vehicle-day); C_skm = C_vkm / seats.
- Price: P_pkm = C_pkm / ((1 − r)(1 − p)) · (1 + VAT), with profit margin r = 0.03, payment fee p = 0.0044 and VAT = 0.08
  (§2.1.3, p. 7; App. B.4, p. 42).
- "Cost" is the production cost of the fleet operator; "price" adds the margin, VAT and the fee (§2.4, p. 10).
- The direct cost of a trip excludes the empty access trip; the full cost includes it; "an operator must cover the full
  cost of the trip" (§2, p. 4).
- Software: R with an input interface in Excel, "available from the authors on request" (p. 11).

**Currency and price year.**
- All values are in Swiss francs (CHF), Swiss prices. The paper states no price year. The sources are of 2016–2017,
  accessed from Oct 2016 to Apr 2017 (reference list, pp. 31–36). Exchange rates and purchasing power parities are of 2016:
  CHF/US$ 1.0 and 1.2; €/US$ 0.9 and 0.7 (footnote 1, p. 2).
- Tables 1–2 include the Swiss VAT of 8 % (§2.1.1, p. 4). For fleets, VAT is deducted "where appropriate" (§2.1.3,
  pp. 6–7), item by item as in App. B.2 (p. 40).

**Fixed vehicle costs, private ownership** (Table 1, p. 5; App. B.1, p. 39; CHF, VAT included).

| Item | Solo | Midsize | Van | Minibus |
|---|---|---|---|---|
| Seats | 1 | 4 | 8 | 20 |
| Acquisition [CHF] | 13,000 | 35,000 | 66,000 | 70,000 |
| Interest [CHF/a] | 260 | 700 | 1,320 | 1,400 |
| Insurance [CHF/a] | 500 | 1,000 | 1,200 | 1,400 |
| Tax [CHF/a] | 120 | 250 | 700 | 1,100 |
| Parking [CHF/a] | 1,500 | 1,500 | 1,500 | 1,500 |
| Toll [CHF/a] | 40 | 40 | 40 | 2,200 |

- Sources (pp. 4–5): manufacturers' Swiss websites (accessed 1 Feb 2017), medium equipment; interest from an annuity loan at
  7.9 % over 5 years; insurance: the cheapest fully comprehensive offer on Comparis, Canton of Zurich, 30,000 km per year;
  tax from the Canton of Zurich; parking: the Swiss average for private cars (TCS 2016); toll: the motorway sticker, and a
  lump-sum heavy-vehicle charge for the minibus.
- Private depreciation: one tenth of the acquisition cost per year (p. 4); for a midsize, 3,500 CHF per year (p. 5).

**Variable vehicle costs, private ownership** (Table 2, p. 6; App. B.1, p. 39; CHF per 100 km).

| Item [CHF/100 km] | Solo | Midsize | Van | Minibus |
|---|---|---|---|---|
| Depreciation | 2.60 | 7.00 | 13.20 | 14.00 |
| Maintenance | 2.38 | 6.40 | 12.07 | 12.80 |
| Cleaning | 2.00 | 3.00 | 4.00 | 5.00 |
| Tires | 2.00 | 2.00 | 2.00 | 2.00 |
| Fuel | 5.60 | 7.98 | 12.88 | 20.30 |
| Toll | 0.00 | 0.00 | 0.00 | 0.00 |

- Fuel at 1.40 CHF per litre (p. 6); consumption 4.3, 5.7, 9.3 and 14.2 l/100 km (App. B.1, footnote M, p. 39). Tires: two
  sets of 300 CHF and two changes of 100 CHF per year for 50,000 km (p. 6). Private cleaning: 8 times a year (p. 6).
- Two slips, my reading: the text gives 11.67 CHF per 100 km of distance depreciation for a midsize (p. 5), Table 2 gives
  7.00; and 4.3, 9.3 and 14.2 l/100 km at 1.40 CHF/l give 6.02, 13.02 and 19.88 CHF/100 km, not 5.60, 12.88 and 20.30 (my
  arithmetic; only the midsize matches). The paper does not explain either.

**Adjustments for electric, automated and fleet vehicles** (App. B.2, p. 40; text §2.1.3, pp. 6–7; §2.3, pp. 8–9).

| Item | Electric | Automated | Fleet | VAT deductible |
|---|---|---|---|---|
| Acquisition | – | +20 % | −30 % | yes |
| Insurance | −35 % | −50 % | −20 % | yes |
| Tax | −100 % | – | – | no |
| Parking | – | – | +133 % | yes |
| Toll | – | – | – | yes |
| Maintenance | +28 % | – | −25 % | yes |
| Cleaning | – | see App. B.4 | see App. B.4 | no |
| Tires | – | −10 % | −25 % | yes |
| Fuel | −50 % | −10 % | −5 % | yes |

- Fleet (§2.1.3, p. 6): vehicles are written off over 300,000 km, not over ten years; interest 1.5 % over 3 years (from a
  Sixt bond at 1.125 %); parking +133 % (Schlesiger 2014).
- Electric (§2.3.1, pp. 8–9): purchase price as the conventional car; the battery is depreciated in maintenance, replaced
  every 150,000 km, at 252 CHF/kWh to the customer (227 US$/kWh plus margin and VAT); for the e-Golf (24.2 kWh) this adds
  0.04 CHF/km; other maintenance −35 %; net +28 %. "Fuel" −50 % from the energy use of the Golf and the e-Golf at the prices
  of fuel and of electricity (the private tariff of ewz, the electricity utility of the city of Zurich; App. B.2,
  footnote K).
- Automated (§2.3.2, p. 9): price +20 % (IHS 2014); fuel −10 %; maintenance unchanged, because new sensors need upkeep;
  insurance −50 %, an estimate "highly uncertain".

**General cost parameters** (App. B.4, p. 42).

| Parameter | Value | Location of the source or reason |
|---|---|---|
| Vehicle lifetime, professional | 300,000 km | Klose 2012 |
| Vehicle lifetime, private | 10 years | §2.1.1 |
| Cleaning price | 15 CHF per cleaning | self-service car wash, Zurich |
| Cleaning frequency, private | 8 per year | abh Market Research 2007 |
| Cleaning frequency, conventional fleet | 183 per year | "Cleaned every second day" |
| Cleaning frequency, automated fleet | 0.025 per trip (every 40th trip, p. 7) | a car-sharing operator, private communication |
| Driver's hourly wage (employer cost) | 35 CHF per hour | Swiss taxi salaries; p. 7 |
| Overhead per vehicle-day | 14 CHF | App. A |
| Vehicle management (operations) per vehicle-day | 10 CHF | App. A |
| Interest, private / commercial | 7.9 % / 1.5 % per year | pp. 5–6 |
| Credit period, private / commercial | 5 / 3 years | pp. 5–6 |
| VAT; profit margin; payment fee | 8 %; 3 %; 0.44 % | p. 7 |

- Cleaning, my arithmetic: 15 CHF × 0.025 = 0.375 CHF per trip. Divided by the urban trip length of 3.0–3.4 km, this gives
  0.11–0.125 CHF per passenger-km, close to the 0.117 CHF/pkm of Table 3. So the cleaning cost scales with the trips served.
- Overhead and vehicle operations (App. A, pp. 37–38): from the US National Transit Database (Federal Transit Administration
  2016), 527 van-pooling and demand-responsive services of 430 agencies, fleets of 1 to 1,840 vehicles. Overhead per
  vehicle-day ranges from 0.60 to 311.44 US$ for fleets up to 150 vehicles, and 1.39 to 15.47 US$ above 150 (two agencies
  excepted). Neither fleet size (p-values 0.14 and 0.53) nor average capacity (0.62) has a significant effect. The medians
  for fleets of 150 or more, 10.24 US$ (overhead) and 8.39 US$ (vehicle operations) per vehicle-day, are scaled to Swiss
  unit labour costs (Neff et al. 2015): about 14 and 10 CHF per vehicle-day.
- The overhead covers "management, human resources, fleet-coordination, advertising, etc." and is "assumed to depend on the
  fleet size and composition" (§2.1.3, p. 7). The values used are flat per vehicle-day, with no fleet-size effect (App. A).

**Utilisation assumptions for fleets** (§3, pp. 12–14; App. C.1, pp. 44–45; Zurich region).

| Parameter | Peak | Off-peak | Night |
|---|---|---|---|
| Operation hours, automated [h] | 3.80 | 7.60 | 9.60 |
| Operation hours, conventional [h] | 3.80 | 7.60 | 8.60 |
| Relative active time (passengers on board) | 57 % | 59 % | 30 % |
| Occupancy, taxi, persons (share of 4 seats) | 1.34 (33.5 %) | 1.46 (36.5 %) | 1.43 (35.75 %) |
| Occupancy, pooled, persons (share of 4 seats) | 2.6 (65 %) | 2.4 (60 %) | 2.3 (57.5 %) |
| Speed, urban / regional [km/h] | 20.6 / 31.3 | 21.9 / 32.2 | 23.7 / 34.0 |
| Passenger trip length, urban / regional [km] | 3.4 / 8.0 | 3.0 / 5.9 | 3.4 / 7.1 |
| Empty rides, urban / regional | 8 % / 15 % | 8 % / 15 % | 8 % / 15 % |
| Maintenance rides | 5 % | 5 % | 5 % |

- Sum of operation hours, my arithmetic: 21.0 h per day for an automated vehicle, 20.0 h for a conventional one. The text
  says automated services run "throughout the day, except for maintenance"; 5 % of the time is subtracted at peak and
  off-peak, 20 % at night (p. 12).
- Sources: active time from Bösch, Ciari and Axhausen 2016 (*Required autonomous vehicle fleet sizes to serve different
  levels of demand*, TRR 2542; not read), for the case in which "a substantial part of the population" uses the service
  for all trips (p. 12); taxi occupancy as for private cars (microcensus 2010); pooled occupancy from the
  International Transport Forum 2015; empty rides from Fagnant et al. 2015 (urban) and Bösch et al. 2016 (regional);
  maintenance rides from car-sharing experience (pp. 13–14).
- The values reflect today's market and prices; with "radically lower costs", occupancy would be lower and trips longer
  (p. 14; §7.2, p. 28).

**Results.**
- Validation (§4, pp. 14–15): a private midsize car costs 0.69 CHF/km in the model against 0.71 CHF/km by TCS 2016. A
  conventional urban taxi costs 3.38 CHF/km; the Zurich taxi tariff is 8.00 CHF plus 5.00 CHF/km, and UberPop 3.00 CHF plus
  0.30 CHF/min plus 1.35 CHF/km.
- Cost structure of an individual taxi, urban, midsize, not electric (Table 3, p. 19; Fig. 1, p. 16), CHF per pkm:

| Item | Conventional taxi | Automated taxi | Share, automated |
|---|---|---|---|
| Overhead and vehicle operations | 0.083 | 0.080 | 19.6 % |
| Salaries | 2.409 | – | – |
| Fuel | 0.057 | 0.051 | 12.5 % |
| Cleaning | 0.026 | 0.117 | 28.8 % |
| Parking and tolls | 0.033 | 0.032 | 7.9 % |
| Tax | 0.002 | 0.002 | 0.6 % |
| Insurance | 0.008 | 0.004 | 0.9 % |
| Depreciation | 0.061 | 0.073 | 18.0 % |
| Interest | 0.002 | 0.002 | 0.5 % |
| Maintenance and wear | 0.047 | 0.046 | 11.3 % |
| Sum | 2.728 | 0.407 | 100 % |

- Cost per pkm by mode, without electrification (Fig. 2, p. 18): urban individual taxi 2.73 → 0.41 with automation; urban
  pooled taxi 1.61 → 0.29; urban bus 0.53 → 0.24; private car 0.48 → 0.50; regional individual taxi 1.92 → 0.32; regional
  pooled taxi 1.13 → 0.21; regional bus 0.89 → 0.40; rail 0.47 → 0.44.
- Detailed costs of automated taxis (App. D, pp. 47–48), CHF per vehicle-km, seat-km and passenger-km:

| Vehicle, area, operation | Propulsion | Per vkm | Per seat-km | Per pkm |
|---|---|---|---|---|
| Midsize, urban, not pooled | electric | 0.48 | 0.12 | 0.39 |
| Midsize, urban, not pooled | not electric | 0.51 | 0.13 | 0.41 |
| Midsize, urban, pooled | electric | 0.58 | 0.15 | 0.28 |
| Midsize, urban, pooled | not electric | 0.61 | 0.15 | 0.29 |
| Midsize, regional, not pooled | electric | 0.35 | 0.09 | 0.31 |
| Midsize, regional, pooled | electric | 0.39 | 0.10 | 0.20 |
| Solo, urban, not pooled | electric | 0.34 | 0.34 | 0.39 |
| Van, urban, pooled | electric | 0.74 | 0.09 | 0.35 |
| Minibus, urban, pooled | electric | 0.98 | 0.05 | 0.24 |
| Midsize, urban, not pooled, with driver | not electric | 3.38 | 0.85 | 2.73 |

- Prices with margin, VAT and fee, automated and electric (Fig. 3, p. 23), CHF per pkm: urban aTaxi 0.43, shared aSolo 0.43,
  city bus 0.25, private car 0.47 (0.17 variable cost only); regional aTaxi 0.34, aSolo 0.32, bus 0.42, private car 0.47.
- At full load, automated and electric (§6.2, Fig. 4, p. 24): midsize 0.24 CHF/pkm (−78 %), van 0.21, minibus 0.17.
- Shares (§5.1, p. 17; §7.1, p. 26): cleaning is "almost one-third" of the automated taxi's cost and overhead 20 %;
  overhead, parking, maintenance and cleaning make "two thirds of the total cost of aTaxis".
- Robustness (§5.3, Table 5, p. 21), urban pooled midsize, automated: +10 % vehicle price gives +1.5 % cost per pkm; +10 %
  overhead, +1.0 %; +10 % active time, −2.2 %. A linear approximation holds for active times of 30–90 % (p. 20).

**Limits, as stated** (§7.2, pp. 27–28, unless noted).
- Overhead costs of shared services are "well-kept secrets"; the US data vary widely among companies of similar size; the
  overhead estimates "must be treated with caution".
- The effects of automation are uncertain; the insurance effect is "highly uncertain" (§2.3.2, p. 9).
- Usage values come from today's market; they would change with much lower costs (§3, p. 14).
- Policies (road pricing, subsidies), cross-subsidies, pricing strategies, staff on board and premium vehicles are ignored.
- Larger fleets' vehicle management costs and resized buses are not covered (p. 28).
- Depreciation is linear in age or distance; loan cash flows are not modelled (pp. 5–6).

**Relevance to our study (my reading).**
- The cost form is a cost per vehicle-day, plus a cost per vehicle-km, plus a cost per hour on duty (§2.4). For a robotaxi
  the hourly term is zero (no driver). The fleet's depreciation is per km (300,000 km). Cleaning is per trip (App. B.4),
  but the formula has no per-trip term, and the paper does not say how cleaning enters it. So the form is the template's
  example form, plus a per-trip term for cleaning.
- The four car types with seats, prices and per-km costs are a ready catalogue for our knob *vehicle type* (capacity,
  cost). Emissions are not given.
- Utilisation (active time, empty share, occupancy) is an input here and an output of our runs. The per-pkm results hold
  only for the assumed utilisation; the inputs of C must be the per-vehicle and per-km items, not the per-pkm results.

### 2. Hörl et al. 2021: a cost-covering automated taxi service in Zurich

**Bibliographic data.** Sebastian Hörl, Felix Becker, Kay W. Axhausen, *Simulation of price, customer behaviour and system
impact for a cost-covering automated taxi system in Zurich*, Transportation Research Part C 123 (2021) 102974,
doi:10.1016/j.trc.2021.102974; received 23 Jul 2020, accepted 6 Jan 2021, online 3 Feb 2021; open access, CC BY 4.0
(p. 1). IVT, ETH Zurich. Funded through the project SVI 2016/001 (Acknowledgements, p. 22).
- The local PDF is the **published journal version**, from the ETH Research Collection (doi:10.3929/ethz-b-000451099,
  "Journal Article", cover page). It is not an IVT working paper, although the file name carries "ab1575".
- Record A lists the same DOI under *Leads not read* (Crossref, 11 Dec 2026).
- Local copy in `data/literature/hoerl2021/` (git-ignored).

**Evidence basis.** Read in part (11 Dec 2026), local PDF of 30 pages (the ETH cover page and journal pp. 1–29; printed
page n is PDF page n + 1).
- Read in full: abstract and §1 *Introduction* (pp. 1–2); §2 *Background* (pp. 2–4); §3 *Methodology*, opening part
  (pp. 4–5, Fig. 2); §3.1 *Cost structure model* (pp. 5–6, Eqs. 1–2); §3.3 *Baseline simulation* and §3.4 *AMoD
  simulation* (pp. 9–10); §4 *Simulation*, opening part; §4.1 *Operator perspective* with §4.1.1–§4.1.2 (pp. 10–12,
  Figs. 5–6); §4.2 *User perspective*, opening part, with §4.2.1 *Temporal use and waiting time analysis*, §4.2.2 *Prices*
  and §4.2.3 *Trip distance analysis* (pp. 12–14, Figs. 7–9); §5 *Discussion* with Table 3 and §5.1–§5.3 (pp. 17–21);
  §6 *Conclusion* (p. 21); the acknowledgements; Appendix B *Convergence and run time* (pp. 24–26, Table B.4, Fig. B.17).
- Pages with equations, tables and figures were rendered and read as images: pp. 2, 5, 6, 10–13, 18, 24–26.
- Figs. 5 and 6: the values below were read from the vector data of the PDF (the plotted lines, mapped to the grid
  lines; my extraction, accurate to about 1 %). They are means over five seeds.
- **Not read**: §3.2 *Discrete choice-based demand estimator* (pp. 6–9; another agent reads it; its first lines were seen
  on the image of p. 6); §4.2.4 *Mode-specific distance distributions and shifts* (p. 14); §4.3 *System perspective*, with
  §4.3.1 *Mode share analysis*, §4.3.2 *Road distance vs. use of space* and §4.3.3 *Congestion and road use* (pp. 15–17);
  Appendix A *Baseline model* (pp. 22–24); the reference list, consulted for single entries only.

**Setting** (§3.3–§4, pp. 9–10).
- MATSim with a queue-based traffic simulation over 24 h; a 10 % sample of over 2 million agents within 30 km of the
  centre of Zurich; about 150,000 links; public transport (PT) by schedule, without crowding (§3.3, p. 9).
- Mode choice by a survey-based logit model (§3.2, not read). In each iteration, 5 % of the agents choose again (p. 9).
- Automated mobility on demand (AMoD): one passenger per ride, door to door. Dispatching by a load-balancing heuristic
  (Bischoff and Maciejewski 2016), every 10 s. No rebalancing and no pooling (§3.4, p. 9; §5.1, p. 19). Every request
  issued must be served (p. 9).
- Service rules (§3.4, p. 10): trips must start and end in the operating area (Fig. 3: the city, in hexagonal zones of
  500 m radius); trips shorter than 0.25 km are excluded; AMoD is not offered when the predicted wait exceeds 15 min.
- Fleets of 1,000 to 8,000 vehicles in the text; Figs. 5–6 show 500 to 9,000. Base fares 0, 1 and 2 CHF. Five seeds per
  case. The 10 % runs are scaled up in all results (§4, p. 10).
- Vehicles are battery-electric and automated (§5.2, p. 20). The vehicle model and the seats are not stated (search for
  "midsize", "Golf", "seat": no hit outside the survey).

**Cost model** (§3.1, pp. 5–6).
- The costs come from Bösch et al. 2018, with three reference quantities: per km, per trip (cleaning) and per vehicle.
  They are fed with the utilisation and empty distance measured in the simulation, not with Bösch's assumed ones (p. 5).
- Eq. 1: C_Fleet = c_perDistance · d_fleetDistance + c_perTrip · n_numberOfTrips + c_perVehicle · n_fleetSize.
  - d_fleetDistance: all distance driven by the fleet, with and without passengers.
  - n_numberOfTrips: customer trips served (served requests). n_fleetSize: the fleet size, a fixed parameter.
- Values, "From Bösch et al. (2018) we derive" (p. 5):

| Unit cost | Value | Unit |
|---|---|---|
| c_perDistance | 0.098 | CHF per vehicle-km |
| c_perTrip | 0.375 | CHF per served trip |
| c_perVehicle | 33.30 | CHF per vehicle and day |

- The derivation is not shown. No price year and no VAT treatment are stated (search for "VAT", "price year": no hit).
  Bösch's values are Swiss prices of 2016–2017 (entry 1).
- The paper calls the operator non-profit: it "would neither make losses nor profits", like "a public entity" (§5.1,
  p. 18). A profit margin is named as future work (p. 18).

**The cost-covering price** (§3.1, Eq. 2, p. 6; §3.4, p. 10; Appendix B, pp. 24–26).
- The trip price is a base fare b, a fixed parameter, plus a distance fare p_AMoD times the in-vehicle distance (p. 6;
  §4.2.2, p. 13).
- Eq. 2: p_AMoD = max{0, (C_Fleet − b · n_numberOfTrips) / d_customerDistance}, in CHF per passenger-km, where
  d_customerDistance is the distance driven with a paying customer. When base-fare revenue exceeds the cost, the distance
  fare is 0 and the operator makes a profit; most cases are in the "non-profit zone" (p. 6).
- The loop (Fig. 2, p. 5): mobility simulation → measurement (utilisation, empty distance, travel and waiting times) →
  cost calculator → price → mode choice → simulation.
- Start: 25 iterations at a fixed price of 0.7 CHF, then the price of the cost model; waiting times by zone and 15-min bin
  start at 10 min (§3.4, p. 10).
- Stop: when requests, distance fare, waiting times and travel times "stabilize around a stochastic equilibrium" (p. 10).
  Two tests per metric (App. B, Eqs. B.1–B.4): |x_i − μ_i| ≤ T_μ, with μ_i the mean over the last H = 50 iterations;
  |λ_i − μ_i| ≤ T_λ, with λ_i = μ_(i−25), the mean 25 iterations earlier.

| Metric (Table B.4, p. 25) | T_μ | T_λ |
|---|---|---|
| Requests (scaled up) | 1,000 | 1,000 |
| Distance fare [CHF/km] | 0.01 | 0.01 |
| Waiting-time error [s] | 15 | 1 |
| Travel-time error [s] | 60 | 1 |

- After iteration 25 the price jumps to about 0.9 CHF at 4,000 vehicles and to almost 1.2 CHF at 6,000; it then settles
  (App. B, p. 26; Fig. B.17: about 0.56, 0.70 and 0.92 CHF/km at 2,000, 4,000 and 6,000 vehicles).
- Above about 10,000 vehicles the loop diverges: the fare "tends towards infinity" and demand falls to zero (p. 26).
- Run time: about 220 s per iteration; 8 h for small fleets, 14 h and about 200 iterations for 8,000 vehicles; 1,627 h
  for all runs of the paper (App. B, p. 26; §5.3, p. 20).

**Results at equilibrium**, base fare 0 (Figs. 5–6, pp. 10–11, vector data; Fig. 6d gives mean and maximum per vehicle).

| Fleet | Requests per day | Mean wait [min] | 90 % wait [min] | Distance fare [CHF/km] | Cost per day [CHF] | Fleet vkm per day | Empty share | vkm per vehicle-day (mean / max) |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 64,200 | 9.4 | 19.1 | 0.49 | 85,600 | 288,000 | 34.4 % | 288 / 349 |
| 2,000 | 96,300 | 6.8 | 14.0 | 0.56 | 146,700 | 450,000 | 36.4 % | 225 / 296 |
| 4,000 | 119,300 | 3.2 | 6.2 | 0.70 | 223,400 | 463,000 | 25.0 % | 115 / 189 |
| 5,000 | 119,800 | 2.6 | 5.2 | 0.80 | 254,900 | 442,000 | 22.0 % | 88 / 178 |
| 8,000 | 101,200 | 1.7 | 3.6 | 1.36 | 334,200 | 322,000 | 16.7 % | 43 / 107 |

- Demand rises to a maximum near 4,000–5,000 vehicles and then falls, because the cost-covering fare rises (Fig. 5a;
  §5.1, p. 18). A higher base fare lowers demand (p. 11). At 4,000 vehicles, base fares 1 and 2 CHF give 115,000 and
  109,100 requests and distance fares of 0.32 and 0 CHF/km; with 2 CHF the distance fare is 0 up to 4,000 vehicles
  (Fig. 5c).
- The text rounds: at 4,000 vehicles, a mean wait of "4 min" and a 90 % wait under 7.5 min (p. 11), and a daily cost of
  "about 220,000 CHF" (pp. 11–12). The abstract gives "around 150,000 requests per day" and 0.75 CHF/km at 4,000
  vehicles. Fig. 5a peaks near 120,000 requests; 150,000 is not in the figures read.
- Table 3 (p. 18), values marked "Approximative": 0.50 CHF/km with 2,000 vehicles, 100,000 requests, 7 min; 0.75 CHF/km
  with 5,000, 125,000, 4 min; 1.40 CHF/km with 8,000, 100,000, 2 min. In purchasing power parity of 2019 (OECD 2020): 0.44,
  0.65 and 1.22 PPP/km.
- Empty share about 35 % at 2,000 vehicles and under 20 % for large fleets (p. 12). Mean AMoD trip 2.8–3.4 km; 2.88 km at
  4,000 vehicles with base fare 0; a 2 CHF base fare adds about 0.5 km (Fig. 9, pp. 13–14).
- Prices paid per trip (Fig. 8, p. 13, my reading of the image): with base fare 0 the distribution peaks at 0.5–0.9 CHF
  (2,000 to 6,000 vehicles), with a long tail up to 5 CHF; with 1 CHF the peak moves to 1.3–1.5 CHF, and with 2 CHF
  (6,000 vehicles only) to about 2.3 CHF.
- Context (§5.2, p. 19): a private car costs about 0.70 CHF/km in full, so a fleet of up to 4,000 vehicles is
  competitive; a PT single ticket costs 4.40 CHF (0.55 CHF/km for 8 km), a monthly pass 85 CHF (0.21 CHF/km with 50 rides).

**My checks of Eqs. 1–2 against the figures** (my arithmetic, base fare 0, values of the table above).
- Eq. 1 gives the cost of Fig. 5d within 1 % at all eleven fleet sizes. At 4,000 vehicles: 0.098 × 462,700 + 0.375 ×
  119,300 + 33.30 × 4,000 = 45,300 + 44,700 + 133,200 = 223,300 CHF, against 223,400.
- The vehicle term is 45 % of the cost at 2,000 vehicles, 60 % at 4,000 and 79 % at 8,000. At 4,000 vehicles the per-km
  and the per-trip terms are 20 % each.
- Eq. 2, with the customer distance = fleet vkm × (1 − empty share), gives a fare 8–9 % below Fig. 5c at every fleet
  size (ratio 1.078–1.094, mean 1.086). At 4,000 vehicles: 223,300 / 347,000 km = 0.64 CHF/km, against 0.70. The customer
  distance agrees with requests × mean trip length of Fig. 9 (343,600 km).
- The ratio is close to 1.08/0.9956 = 1.085, which is Bösch's price formula with VAT and payment fee but no margin
  (entry 1, §2.4), or to 1.08 (VAT alone). The paper names no such factor. Not resolved.

**How the three unit costs relate to Bösch et al.** (my reconstruction from entry 1; not in the paper).
- Method: Tables 1–2 and App. B.1–B.4 of Bösch et al. for an automated, electric, midsize fleet vehicle; the adjustments of
  App. B.2 multiplied; VAT removed (÷ 1.08) from the vehicle price and the per-km items. The same steps reproduce Bösch's
  Table 3 per vkm (automated, not electric: depreciation 0.091, maintenance and wear 0.057, fuel 0.063 CHF/vkm) and App.
  D's 0.48 and 0.58 CHF/vkm (urban, electric, not pooled and pooled), at the 241 vkm per vehicle-day that Table 3 implies
  (overhead 24 CHF/day over 0.0995 CHF/vkm).

| Item | Bösch, rebuilt | Hörl et al. |
|---|---|---|
| Per vehicle-day | about 35 CHF: overhead 14, operations 10, parking (+133 %) and sticker 9.7, insurance 0.7, interest about 0.6, tax 0 | 33.30 CHF |
| Per vehicle-km | about 0.19 CHF: depreciation 0.091 (35,000 × 1.2 × 0.7 / 1.08 over 300,000 km), maintenance with battery 0.057, tires 0.013, energy 0.032 | 0.098 CHF |
| Per served trip | 0.375 CHF (15 CHF × 0.025) | 0.375 CHF |

- c_perTrip equals Bösch's cleaning. c_perVehicle is about 5 % below Bösch's per-day items; its exact composition is not
  shown.
- c_perDistance is about half of Bösch's per-km items. Two readings fit: 0.098 = 35,000 × 1.2 × 0.7 / 300,000 exactly,
  that is depreciation alone with VAT; or 0.098 ≈ maintenance + tires + energy (0.101). In both readings, about
  0.09–0.10 CHF/vkm of Bösch's per-km cost is not in Eq. 1. At 4,000 vehicles this is about 42,000–47,000 CHF per day,
  19–21 % of the cost. The paper does not show its derivation, so this remains my reading.

**Limits, as stated.**
- One passenger per ride, no rebalancing, a simple dispatcher; pooling would cut empty distance and its cost (§5.1, p. 19).
- No recharging or charging infrastructure, no maintenance trips, no capacity of pick-up and drop-off points, no parking
  search; each "has the potential to increase the driven distance even more" (§5.2, p. 20).
- Road maintenance of about 0.06 CHF/vkm (Swiss Federal Statistical Office, BFS 2019) is not charged to the operator; it
  "could be done easily by increasing the respective cost in Eq. 1" (§5.2, p. 20).
- No external costs (emissions, noise, accidents) are analysed (§5.2, p. 20).
- No profit margin (§5.1, p. 18). Only mode choice adapts; no departure-time or location choice (§5.3, p. 20).
- 8–14 h per run on a 10 % sample; pooling would need a larger sample (§5.3, pp. 20–21). The Swiss input data are not
  open (p. 21). The recommended policies "have not been validated in simulation" (§6, p. 21).

**Software.** MATSim with its dynamic vehicle routing extension (DVRP) and the AV extension of Hörl 2017 (§3.4, p. 9); the
code is "available as part of the eqasim framework" (§5.3, p. 21, footnote 4). In our repository's history (checked 11 Dec
2026), the eqasim module `automated_vehicles` exists at tag v1.2.1 and was removed in v1.3.0 (`CHANGELOG.md`, lines 148,
209, 218–221). Its `AvCostListener.java` computes fleet cost = cost per vkm × fleet vkm + cost per vehicle × fleet size,
and a price = fleet cost / passenger-km × `priceFactor`, smoothed by α = 0.1; defaults 0.4 per km and 40 per vehicle
(`AvCostParameters.java`). Both files are in `automated_vehicles/src/main/java/org/eqasim/automated_vehicles/mode_choice/cost/`
at tag v1.2.1 (read with `git show`). It has no per-trip term and no base fare. Whether it is the code of the paper is not
checked.

**Relevance to our study (my reading).**
- Eq. 1 is a usable form of C: a cost per vehicle-day, per vehicle-km and per served trip, from three run outputs.
- The operator here covers its average cost; it does not maximise profit. The equilibria are points with Π = 0 for a
  given fleet, not best responses. Our operator chooses N and the fare to maximise Π.
- The per-vehicle term makes large fleets expensive: demand peaks at 4,000–5,000 vehicles and falls beyond (Fig. 5a).
  This supports the lesson that C needs a cost per vehicle.
- The unit costs should not be copied: their derivation is not shown, and the per-km value appears to omit part of
  Bösch's per-km cost (see above).

## Mapping to our cost form C (my reading)

Everything in this section is my reading of the two entries; the numbers are those of the entries, or my reconstruction
where marked.

**The form that fits both sources.** Per simulated day, for a fleet with vehicle types k:

    C(x_O, r) = Σ_k [ c_veh,k · N_k + c_km,k · vkm_k(r) + c_ride · rides_k(r) + c_h,k · hours_k(r) ]

- c_veh,k [CHF per vehicle-day]: the fixed items. Bösch: overhead 14, vehicle operations 10 (flat in fleet size and
  capacity, App. A), parking, insurance, tax, motorway sticker or heavy-vehicle charge, interest. Hörl: 33.30.
- c_km,k [CHF per vehicle-km, empty km included]: depreciation over 300,000 km, maintenance with battery, tires, energy.
- c_ride [CHF per served passenger ride]: cleaning, 15 CHF every 40th ride = 0.375 CHF (Bösch App. B.4; Hörl c_perTrip).
  For pooled rides it counts passengers' rides, not vehicle trips: with this count, Bösch's pooled App. D value rebuilds
  (entry 2, reconstruction).
- c_h,k [CHF per vehicle-hour on duty]: zero for a driverless service. Keep it only for a service with staff on board
  (Bösch's driver: 35 CHF per hour, App. B.4).
- This is the template's example form, "a cost per vehicle plus a cost per vehicle-km" (`scoping.tex`, *Money flows*),
  plus a per-ride term. In Hörl et al., the per-ride term is 20 % of the cost at 4,000 vehicles (entry 2, checks).
- The per-vehicle term is the one that stops a fleet from growing to its cap: in Hörl et al. it is 60 % of the cost at
  4,000 vehicles and 79 % at 8,000 (entry 2, checks).
- Scaling: the template divides every flow by the sample size s. Hörl et al. scale the fleet with the 10 % sample (§4,
  p. 10). If N in x_O is the real fleet, the run holds s · N vehicles, and c_veh applies to the simulated vehicles before
  the division by s. The main agent should fix which N the knob means.

**Values per vehicle type** (my reconstruction from Bösch et al., Tables 1–2 and App. B.1–B.4, automated and electric fleet
vehicle; the method reproduces Bösch's Table 3 and App. D for the midsize, entry 2). CHF, Swiss prices of 2016–2017, VAT
removed from the vehicle price and the per-km items. Parking and insurance keep their VAT: App. B.2 marks both as
deductible, but Bösch's Table 3 parking value (0.032 CHF/pkm) is matched only without the deduction.

| Type | Seats | c_veh [CHF/vehicle-day] | of which parking and toll | c_km [CHF/vkm] | depreciation / maintenance / tires / energy |
|---|---|---|---|---|---|
| Solo | 1 | 34.0 | 9.7 | 0.090 | 0.034 / 0.021 / 0.013 / 0.022 |
| Midsize | 4 | 34.4 | 9.7 | 0.192 | 0.091 / 0.057 / 0.013 / 0.032 |
| Van | 8 | 34.5 | 9.7 | 0.342 | 0.171 / 0.107 / 0.013 / 0.051 |
| Minibus | 20 | 40.6 | 15.6 | 0.388 | 0.181 / 0.114 / 0.013 / 0.080 |

- c_veh includes overhead and operations (24 CHF) and insurance; it excludes interest (about 0.6 CHF per day for the
  midsize, from Table 3). Cleaning, 0.375 CHF per ride, is the same for every type (App. B.4).
- Hörl et al.'s three values (0.098 CHF/vkm; 0.375 CHF per ride; 33.30 CHF per vehicle-day) are of the same price basis.
  Their per-km value is about half of the rebuilt 0.19 CHF/vkm (entry 2). I recommend rebuilding from Bösch's tables, not
  copying Hörl's values.
- Emissions per type are in neither source; the catalogue needs another source for them.

**What needs an adjustment before use** (not computed here).
- Inflation: all values are Swiss prices of 2016–2017 (Bösch's sources, accessed Oct 2016 to Apr 2017; no price year
  stated). They must be brought to the study's price year.
- Vehicle and battery prices: 2017 list prices (accessed 1 Feb 2017) and 227 US$/kWh battery cost (McKinsey 2017).
  Bösch et al. expect battery prices to fall (§2.3.1, pp. 8–9). These items may need new values, not only inflation.
- Energy: petrol at 1.40 CHF/l (Shell 2016; p. 6) and the ewz electricity tariff, accessed in Feb 2017 (App. B.2,
  footnote K).
- VAT: Bösch uses 8 %, the Swiss rate at the time (App. B.4). The rate of the study's price year must be checked.
- Currency: overhead and vehicle operations come from US data in US$, converted with 2016 rates and scaled to Swiss unit
  labour costs (App. A; footnote 1, p. 2). An update must repeat both steps.
- The automation effects (+20 % price, −50 % insurance, −10 % energy) are 2014–2016 forecasts (App. B.2); an update may
  replace them.

**What our run outputs must hold**, per vehicle type k.
- N_k: the vehicles of each type. The fleet file holds the type of each vehicle (`spec.tex`, *Fleet generation*,
  *Writes*).
- vkm_k: all distance driven, empty included, per vehicle. It comes from the vehicle movements in the events (`spec.tex`,
  *Data available for the metrics*, row *Vehicle movements with times*).
- rides_k: the served rides per vehicle, from `eqasim_drt_passenger_rides.csv`, column `vehicle_id`, joined to the fleet
  file (`spec.tex`, same table, row *Robotaxi rides*). This file is written only when `eqasim.analysisInterval` > 0.
- hours_k: only if c_h ≠ 0; the service window of each vehicle is in the fleet file (`spec.tex`, *Fleet generation*:
  0 to 30 h in the supplied fleet).
- For checks against both sources: passenger-km (column `distance` of the rides file) and the empty share.
- Bösch's per-pkm results assume about 241 vkm per vehicle-day in urban use (my arithmetic: 24 CHF of overhead per day
  over 0.080 CHF/pkm × 1.244 pkm/vkm, from Table 3 and App. D). Hörl's runs give 115 vkm at 4,000 vehicles and 225 at
  2,000. So per-pkm costs from Bösch cannot be used as C: C must be computed from the run's own vkm, rides and N.

**Not part of C.** Hörl et al. propose charging road maintenance, about 0.06 CHF/vkm (BFS 2019), to the operator (§5.2,
p. 20). In our template a charge by the municipality is the tax T, a rate per vehicle-km (`scoping.tex`, *Money flows*),
not part of C.

## Answer for the main agent

- **Bösch's cost form.** Cost per vehicle-day = fixed vehicle cost + overhead + cost per vkm × vkm per day + cost per hour
  on duty × hours (Bösch et al., §2.4, p. 11). Fleet vehicles depreciate over 300,000 km (§2.1.3, p. 6); cleaning costs
  15 CHF every 40th ride (App. B.4, p. 42).
- **Overhead.** 14 CHF overhead plus 10 CHF vehicle operations per vehicle-day, from US transit medians for fleets of 150
  or more; to be "treated with caution" (Bösch et al., App. A, pp. 37–38; §7.2, p. 28).
- **Automated taxi cost.** Urban, midsize, not electric: 0.407 CHF/pkm, of which cleaning 29 %, overhead 20 %,
  depreciation 18 % (Bösch et al., Table 3, p. 19). Electric: 0.48 CHF/vkm not pooled, 0.58 CHF/vkm pooled (App. D,
  p. 47).
- **Price basis.** CHF, Swiss prices of 2016–2017, no price year stated; VAT 8 % in Tables 1–2, deducted for fleets
  (Bösch et al., §2.1.1, p. 4; App. B.2, p. 40).
- **Hörl's fleet cost.** C = 0.098 CHF/vkm × fleet vkm + 0.375 CHF × served trips + 33.30 CHF × fleet size, per day
  (Hörl et al., §3.1, Eq. 1, p. 5).
- **Hörl's cost-covering fare.** p = max{0, (C − b · trips) / customer-km}, iterated with demand until requests, fare
  and waits converge (Eq. 2, p. 6; App. B, Table B.4).
- **Hörl's results.** Demand peaks near 120,000 requests per day at 4,000–5,000 vehicles. At 4,000: 0.70 CHF/km,
  223,000 CHF per day, 25 % empty, 115 vkm per vehicle-day (Figs. 5–6, vector data). The vehicle term is 60 % of the cost
  (my arithmetic).
- **Two problems in Hörl's numbers** (my reconstruction). Their 0.098 CHF/vkm is about half of Bösch's rebuilt
  0.19 CHF/vkm, so a per-km item seems missing. Their plotted fares are 8–9 % above Eq. 2 at every fleet size; this is
  not explained.
- **Recommended form of C.** Σ_k (c_veh,k · N_k + c_km,k · vkm_k + 0.375 CHF · rides_k), with values rebuilt from Bösch's
  tables per vehicle type (section *Mapping*). Runs must report, per type: vehicles, vkm (empty included), served rides.
- **Adjustments.** All values need inflation to the study's price year. The vehicle, battery and energy prices of 2017
  and the US-based overhead need new values or a currency and labour-cost update (section *Mapping*).

## Needs a download

| Work | URL | Size | Why it is needed |
|---|---|---|---|
| Becker, H., Becker, F., Abe, R., et al. 2020, *Impact of vehicle automation and electric propulsion on production costs for mobility services worldwide*, Transportation Research Part A 138, 105–126 | https://doi.org/10.1016/j.tra.2020.04.021 (CC BY, OpenAlex record, 11 Dec 2026); working paper: http://hdl.handle.net/20.500.11850/341751 | not checked | Hörl et al. point to it "For costs in other cities worldwide" (footnote 1, p. 5). It extends the model of entry 1, possibly with later prices and a revised overhead. It may replace the 2016–2017 values. |
| Bösch, Ciari, Axhausen 2016, *Required autonomous vehicle fleet sizes to serve different levels of demand*, Transportation Research Record 2542, 111–119 (as in Bösch et al.'s reference list; Hörl et al. list the same paper with the title in another order) | not searched | not checked | Source of Bösch's active-time values (§3, p. 12). Lower priority: our runs measure utilisation. |
| BFS 2019, *Kosten und Finanzierung des Verkehrs 2016* (costs and financing of transport), Swiss Federal Statistical Office | not searched | not checked | Source of the road maintenance cost of about 0.06 CHF/vkm (Hörl et al., §5.2, p. 20). For the tax T, not for C. Lower priority. |
