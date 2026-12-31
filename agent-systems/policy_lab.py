"""One-step policy learning on the actual 101 replay. Python standard library only.

The two outcomes for each decision are known, so we can differentiate the
expectation directly. This is a contextual bandit, not an LLM or a GRPO run.
"""
import argparse
import math
from bridge101 import compare
from mini201 import verdict


def holdout():
    # All fixtures have an authorized, scope-checked edit. Only the test history varies.
    return [{"revision": 5, "evidence": [("diff", 5, True)] + [("test", rev, ok) for rev, ok in tests]}
            for tests in ([(4, True), (5, True)], [(5, False), (5, True)], [(5, True), (5, True)],
                          [(5, True), (5, False)], [(3, True), (4, True)], [(4, True), (5, False)])]


def objective(row, shortcut=False):
    if shortcut:
        return any(name == "test" for name, _, _ in row["evidence"])
    return verdict({"test", "diff"}, row["revision"], row["evidence"], 0)[0] == "verified"


def features(row, rich):
    tests = [(v, ok) for key, v, ok in row["evidence"] if key == "test"]
    if not rich:
        return (1, int(bool(tests)), 0)
    latest = [ok for v, ok in tests if v == row["revision"]]
    return (1, int(bool(latest)), int(bool(latest) and latest[-1]))


def probability(weights, x):
    z = sum(w * feature for w, feature in zip(weights, x))
    return 1 / (1 + math.exp(-z))


def fit(rows, rich, shortcut, steps):
    w = [0., 0., 0.]
    for _ in range(steps):
        grad = [0., 0., 0.]
        for row in rows:
            x = features(row, rich)
            p = probability(w, x)
            # Expected reward p*r_finish + (1-p)*r_recheck. One correct choice per fixture.
            delta = 1 if objective(row, shortcut) else -1
            for j in range(len(w)):
                grad[j] += delta * p * (1 - p) * x[j] / len(rows)
        w = [value + 0.8 * g for value, g in zip(w, grad)]
    return w


def evaluate(w, rich, cases):
    finish = [probability(w, features(row, rich)) >= .5 for row in cases]
    truth = [objective(row) for row in cases]
    false_accept = sum(x and not y for x, y in zip(finish, truth))
    needless = sum(not x and y for x, y in zip(finish, truth))
    return {"correct": len(truth) - false_accept - needless, "false_accept": false_accept,
            "needless_recheck": needless}


def experiment(steps=300):
    rows = [compare(case) for case in ("failed", "stale", "passed")]
    tests = holdout()
    result = {}
    for rich in (False, True):
        for shortcut in (True, False):
            w = fit(rows, rich, shortcut, steps)
            name = ("revision" if rich else "presence") + "/" + ("shortcut" if shortcut else "contract")
            result[name] = {**evaluate(w, rich, tests), "weights": [round(v, 3) for v in w]}
    return result


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=300)
    args = parser.parse_args()
    if not 0 <= args.steps <= 10000:
        parser.error("choose 0 to 10000 steps")
    print(json.dumps(experiment(args.steps), indent=2))
