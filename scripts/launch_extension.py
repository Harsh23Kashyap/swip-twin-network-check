"""Run the sealed extension runner once inside a gzip receipt, then record the run in results/extension-run.json."""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUNNER = os.path.join(PKG, "scripts", "run_extension.py")
CMD = [PY, "-W", "ignore", RUNNER]


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        raise SystemExit("seal broken: " + "; ".join(problems))
    started = now()
    rec = integrity.run_with_receipt(CMD, os.path.join(PKG, "results", "receipts", "extension-run.json.gz"),
                                     cwd=PKG, timeout=1800, inputs=[RUNNER, os.path.join(PKG, "src", "swipbench.py")])
    finished = now()
    outputs = [p for p in ("results/extension-results.json", "results/extension/rows.json",
                           "results/extension/progress.jsonl", "results/receipts/extension-run.json.gz")
               if os.path.exists(os.path.join(PKG, p))]
    record = {"ran": True, "command": " ".join(CMD), "started": started, "finished": finished,
              "exit_code": rec["returncode"], "timed_out": rec["timed_out"], "outputs": outputs, "receipts": 1}
    if rec["returncode"] != 0:
        record["failure_kept"] = "results/receipts/extension-run.json.gz"
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json"), "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"][-3000:])
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
