"""Print live results, followed by an independent set of expected responses."""
from desk import BASE, evaluate, ask
from fixtures import REVIEW

CHECKS = [
    ('current', {'q':'Can I borrow a camera for seven days?'}, 'The limit is 3 days [N2]'),
    ('past', {'day':'2026-04-30'}, 'The limit is 7 days [N1]'),
    ('boundary', {'day':'2026-05-01'}, 'The limit is 3 days [N2]'),
    ('south', {'branch':'South'}, 'The limit is 7 days [S1]'),
    ('location', {'branch':None}, 'clarify'),
    ('withdrawn', {'ids':['N1','N3','S1']}, 'unknown'),
    ('conflict', {'ids':BASE+['N4']}, 'conflict N2 N4'),
    ('deposit', {'q':'How much is the camera deposit?'}, 'unknown'),
]
if __name__ == '__main__':
    for label, args, _ in CHECKS:
        print(label, ask(**args))
    print('review cases', len(REVIEW))
    failures = evaluate(CHECKS + REVIEW)
    print('failures', len(failures))
    if failures:
        raise SystemExit(str(failures))
