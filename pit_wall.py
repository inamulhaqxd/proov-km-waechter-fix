# pit_wall.py
# Pit Wall: rates every car in a fleet using the real KM-Waechter code.
#   python pit_wall.py fleet_sample.json     -> text table
#   python pit_wall.py --serve               -> one-page dashboard in your browser (step 2)

import json
import sys

from fleet_report import car_wear, fleet_summary
from fleet_utils import km_to_miles
from km_wachter import needs_service


def rate_car(car: dict) -> dict:
    """Rate one car: its wear, its status ("due", "ok" or "no_reading"), and its distance in miles."""
    if "id" not in car or "odometer" not in car:
        raise ValueError(f"every car needs an 'id' and an 'odometer': {car}")
    wear = car_wear(car)
    if wear is None:
        status = "no_reading"
    else:
        status = "due" if needs_service(car) else "ok"
    return {
        "id": car["id"],
        "odometer_km": car["odometer"],
        "odometer_miles": round(km_to_miles(car["odometer"]), 1),
        "wear": None if wear is None else round(wear, 1),
        "status": status,
    }


def rate_fleet(fleet: list[dict]) -> dict:
    """Rate a whole fleet: summary numbers plus the cars, most worn first, unknown readings last."""
    cars = [rate_car(car) for car in fleet]
    cars.sort(key=lambda c: (c["wear"] is None, -(c["wear"] or 0)))
    return {"summary": fleet_summary(fleet), "cars": cars}


def print_table(result: dict) -> None:
    """Print the rated fleet as a text table."""
    s = result["summary"]
    print(f"Fleet: {s['count']} cars | due: {s['due']} | average wear: {s['average_wear']:.1f}%")
    print(f"{'CAR':<10}{'ODOMETER KM':>12}{'WEAR':>10}  STATUS")
    for c in result["cars"]:
        wear = "n/a" if c["wear"] is None else f"{c['wear']:.1f}%"
        print(f"{c['id']:<10}{c['odometer_km']:>12}{wear:>10}  {c['status']}")


def main(argv: list[str]) -> None:
    """Command line entry point."""
    path = argv[1] if len(argv) > 1 else "fleet_sample.json"
    with open(path, encoding="utf-8") as f:
        print_table(rate_fleet(json.load(f)))


if __name__ == "__main__":
    main(sys.argv)
