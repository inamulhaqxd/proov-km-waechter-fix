# Pit Wall — the fleet service board

A one-page dashboard on top of KM-Waechter, the service that decides when a car needs a service.
Drop in a fleet file and see, at a glance, which cars to pull in tonight.

> Vossberg Mobility is a fictional company used for teaching. This is a prototype, not a product in use.

## Who it is for

- **Fleet managers** at leasing and rental companies who keep hundreds or thousands of cars on the road.
- **Workshop planners** who need to know tomorrow's workload today.
- **Partner garages abroad** (the report already supports miles for the UK partner).

## What it is worth to them

- **Fewer surprises.** Cars are flagged at 80% of their 15,000 km service interval, not after they are overdue.
- **Trustworthy numbers.** A car with no last-service reading is shown as "no reading" instead of being
  wrongly flagged or crashing the report. The wear and average maths were fixed (they used to round down to zero).
- **Instant understanding.** A colour bar per car, most worn first, replaces a text report nobody reads.
- **Works across borders.** One click switches the whole board between km and miles.

## How it works

- The page calls the real KM-Waechter code (`needs_service`, `fleet_summary`, `km_to_miles`). There is no second
  copy of the rules, so the board can never disagree with the nightly report.
- Pure Python standard library plus one HTML file. Nothing to install.

## Run it

```
python pit_wall.py --serve        # opens http://127.0.0.1:8765/
python pit_wall.py fleet_sample.json   # same ratings as a text table
```

## Next upgrade

**Crystal Wrench:** add a 0–100 breakdown-risk score per car from `fleet_history.csv`, so the team fixes the risky
cars before the 80% rule would flag them. The data shows distance since the last service predicts breakdowns,
while total mileage does not.
