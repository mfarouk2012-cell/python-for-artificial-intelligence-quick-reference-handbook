from desk import evaluate
from fixtures import REVIEW
bad = evaluate([("x", {}, "unknown")])
print("hold" if bad else "review")
