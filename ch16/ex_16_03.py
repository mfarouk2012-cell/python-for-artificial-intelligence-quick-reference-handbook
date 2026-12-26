from desk import evaluate
from fixtures import REVIEW
bad = evaluate(REVIEW)
print("hold" if bad else "review")
