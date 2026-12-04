
import json
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://localhost:8000"
COUNT = 200


def request(method, path, data=None):
    body = None if data is None else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(
        BASE_URL + path,
        data=body,
        method=method,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.status, response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode("utf-8")


# Populate the queue.
for i in range(COUNT):
    status, _ = request("POST", "/join", {"name": f"Person-{i}"})
    if status != 200:
        raise RuntimeError(f"Join failed: {i}, status={status}")

# Take all entries concurrently.
with ThreadPoolExecutor(max_workers=COUNT) as executor:
    results = list(executor.map(
        lambda _: request("POST", "/next"),
        range(COUNT),
    ))

taken = [body for status, body in results if status == 200]
errors = [(status, body) for status, body in results if status != 200]

expected = {f"Person-{i}" for i in range(COUNT)}
actual = set(taken)

final_status, final_body = request("POST", "/next")

report = {
    "queued": COUNT,
    "successful_takes": len(taken),
    "unique_names": len(actual),
    "duplicate_names": len(taken) - len(actual),
    "missing_names": sorted(expected - actual),
    "unexpected_names": sorted(actual - expected),
    "errors": errors,
    "final_next": {
        "status": final_status,
        "body": final_body,
    },
    "passed": (
        len(taken) == COUNT
        and len(actual) == COUNT
        and actual == expected
        and not errors
        and final_status == 404
        and final_body == "empty"
    ),
}

print(json.dumps(report, indent=2))
