"""Fit tiny context vectors on original labeled phrases and replay the saved model."""
from pathlib import Path
import json
from desk import words, unit, dot, SMALL

ROOT = Path(__file__).resolve().parent
# Each observation pairs a short phrase with the query intent that generated it.
DATA = [('camera', 'photographic gear camera'), ('camera', 'cameras'),
        ('tripod', 'tripod stand support'), ('duration', 'checkout borrow'),
        ('duration', 'loan loans lends keep duration days long'),
        ('cost', 'deposit fee money cost'), ('north', 'north northern'),
        ('south', 'south southern')]


def train(data):
    labels = list(dict.fromkeys(label for label, _ in data))
    weights = {}
    for label, phrase in data:
        for token in words(phrase):
            row = weights.setdefault(token, [0] * len(labels))
            row[labels.index(label)] += 1
    return {'axes': labels, 'weights': weights}


def embed(text, model):
    v = [0] * len(model['axes'])
    for token in words(text):
        for i, count in enumerate(model['weights'].get(token, [])):
            v[i] += count
    return v


def build():
    m = train(DATA)
    m['vectors'] = [embed(d, m) for d in SMALL]
    return m


if __name__ == '__main__':
    saved = json.loads((ROOT/'vectors.json').read_text())
    if build() != saved:
        raise SystemExit('Training data or passages changed. Review before replacing vectors.')
    q = unit(embed('photographic gear checkout', saved))
    print([round(dot(q, unit(d)), 3) for d in saved['vectors']])
