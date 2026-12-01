"""Run the shipped CenAlert Z-score detector (ChebyshevInequality) on one country and write its spikes."""
import argparse
import json
import os
import sys
import time
import warnings

from cenrecall import inputs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--country", required=True)
    ap.add_argument("--out", required=True, help="directory; <CC>.spikes.csv must not exist yet")
    a = ap.parse_args(argv)
    out_path = os.path.join(a.out, f"{a.country}.spikes.csv")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    warnings.filterwarnings("ignore")
    sys.path.insert(0, inputs.UPSTREAM)
    from cenalert.lib.detection import ChebyshevInequality

    series = inputs.load_series(a.country)
    params = inputs.load_params(a.country)
    started = time.time()
    detector = ChebyshevInequality(*params)
    detector.run(series)
    spikes = detector.anomalies()
    seconds = round(time.time() - started, 2)
    os.makedirs(a.out, exist_ok=True)
    with open(out_path, "x") as f:
        f.write(spikes.write_csv())
    print(json.dumps({"country": a.country, "params": params, "spikes": spikes.height, "detect_seconds": seconds}))


if __name__ == "__main__":
    main()
