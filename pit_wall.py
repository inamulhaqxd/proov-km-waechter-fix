# pit_wall.py
# Pit Wall: rates every car in a fleet using the real KM-Waechter code.
#   python pit_wall.py fleet_sample.json     -> text table
#   python pit_wall.py --serve               -> one-page dashboard in your browser (step 2)

import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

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
    total_km = sum(c["odometer_km"] for c in cars)
    distance = {"km": total_km, "miles": round(km_to_miles(total_km), 1)}
    return {"summary": fleet_summary(fleet), "distance": distance, "cars": cars}


def print_table(result: dict) -> None:
    """Print the rated fleet as a text table."""
    s = result["summary"]
    print(f"Fleet: {s['count']} cars | due: {s['due']} | average wear: {s['average_wear']:.1f}%")
    print(f"{'CAR':<10}{'ODOMETER KM':>12}{'WEAR':>10}  STATUS")
    for c in result["cars"]:
        wear = "n/a" if c["wear"] is None else f"{c['wear']:.1f}%"
        print(f"{c['id']:<10}{c['odometer_km']:>12}{wear:>10}  {c['status']}")


HERE = Path(__file__).parent
PORT = 8765


class Handler(BaseHTTPRequestHandler):
    """Serves the one-page dashboard and a tiny JSON API."""

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, code: int, payload: dict) -> None:
        self._send(code, json.dumps(payload).encode("utf-8"), "application/json")

    def do_GET(self) -> None:
        if self.path == "/":
            self._send(200, (HERE / "pit_wall.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/sample":
            fleet = json.loads((HERE / "fleet_sample.json").read_text(encoding="utf-8"))
            self._send_json(200, rate_fleet(fleet))
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path != "/api/rate":
            self._send_json(404, {"error": "not found"})
            return
        try:
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            fleet = json.loads(body)
            if not isinstance(fleet, list) or not fleet:
                raise ValueError("expected a non-empty JSON list of cars")
            self._send_json(200, rate_fleet(fleet))
        except (ValueError, TypeError) as e:
            self._send_json(400, {"error": str(e)})

    def log_message(self, format: str, *args) -> None:
        """Keep the console quiet."""


def serve() -> None:
    """Run the dashboard on localhost and open it in the browser."""
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print(f"Pit Wall is running at {url}  (Ctrl+C to stop)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")


def main(argv: list[str]) -> None:
    """Command line entry point."""
    if "--serve" in argv:
        serve()
        return
    path = argv[1] if len(argv) > 1 else "fleet_sample.json"
    with open(path, encoding="utf-8") as f:
        print_table(rate_fleet(json.load(f)))


if __name__ == "__main__":
    main(sys.argv)
