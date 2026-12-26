"""The Camera Desk. Small, auditable teaching models for a closed vocabulary."""
from collections import Counter, defaultdict
from datetime import date
from math import log, sqrt
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
TODAY = '2026-05-15'
Q = 'How long can I borrow a camera?'
NUM = {'three': 3, 'five': 5, 'seven': 7}
ALL = json.loads((ROOT / 'notices.json').read_text(encoding='utf8'))
BASE = ['N1', 'N2', 'S1', 'N3']
TEXT = {k: v['text'] for k, v in ALL.items()}
SMALL = [TEXT[i] for i in ['N1', 'N2', 'N3']]


def words(s):
    return re.findall(r'\b\w\w+\b', s.lower())


def valid(k, day=TODAY):
    r = ALL[k]
    d = date.fromisoformat(day)
    return date.fromisoformat(r['start']) <= d and (
        r['end'] is None or d < date.fromisoformat(r['end']))


def eligible(ids=BASE, branch='North', item='camera', day=TODAY):
    return sorted({k for k in ids if ALL[k]['branch'] == branch
                   and ALL[k]['item'] == item and valid(k, day)})


def fields(q):
    """Recognize one item and a duration request in the example vocabulary."""
    tokens = words(q)
    items = sorted({'camera', 'tripod'} & set(tokens))
    hints = set(tokens) & {'days', 'long', 'period', 'duration'}
    if len(items) != 1 or not hints or set(tokens) & {'deposit', 'fee', 'price'}:
        return None
    return items[0]


def chunks(s):
    """Return heading, start and exclusive stop in the original text."""
    result = []
    heading = ''
    for match in re.finditer(r'[^\n]+', s):
        if match[0].startswith('# '):
            heading = match[0][2:]
        else:
            result.append((heading, *match.span()))
    return result


def unit(v):
    length = sqrt(sum(x*x for x in v))
    return [x / length for x in v] if length else [0.0] * len(v)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def lexical(q, docs=SMALL):
    """Raw term counts, smoothed IDF, L2 normalization, corpus vocabulary."""
    bags = [Counter(words(d)) for d in docs]
    vocab = sorted(set().union(*bags))
    weights = {w: 1 + log((1 + len(bags)) /
                          (1 + sum(w in b for b in bags))) for w in vocab}

    def vector(bag):
        return unit([bag[w] * weights[w] for w in vocab])

    query = vector(Counter(words(q)))
    return [round(dot(query, vector(b)), 3) for b in bags]


# A supervised, count-based sentence encoder. Each line is one context.
TRAIN = ['camera cameras photographic gear', 'tripod stand support',
         'loan loans borrow lends keep duration days long checkout',
         'deposit fee money cost', 'north northern', 'south southern']


def encode(s, training=TRAIN):
    counts = Counter(words(s))
    return [sum(counts[w] for w in words(group)) for group in training]


def semantic(q, docs=SMALL):
    query = unit(encode(q))
    return [round(dot(query, unit(encode(d))), 3) for d in docs]


def rank(ids, scores):
    pairs = zip(ids, scores, strict=True)
    return sorted({k for k, x in pairs if x > 0},
                  key=lambda k: (-scores[ids.index(k)], k))


def fuse(*lists):
    scores = Counter()
    for seq in lists:
        for r, k in enumerate(dict.fromkeys(seq), 1):
            scores[k] += 1 / (60 + r)
    return sorted(scores, key=lambda k: (-scores[k], k))


def context(ids, limit=120):
    """One budget in characters for evidence only. Never emit a partial row."""
    rows = []
    for k in dict.fromkeys(ids):
        row = f'[{k}] {TEXT[k]}'
        if len('\n'.join(rows + [row])) <= limit:
            rows.append(row)
    return '\n'.join(rows)


def prompt(question, evidence):
    return f'Question: {question}\nEvidence:\n{evidence}'


def days(sentence):
    """Controlled notice grammar: one duration, written as a word."""
    hits = re.findall(r'\b(three|five|seven) days\b', sentence.lower())
    if len(hits) != 1:
        raise ValueError('expected one supported duration')
    return NUM[hits[0]]


# Fit a small bigram language model on original delexicalized examples.
PATTERNS = ['The limit is <n> days <id>', 'The limit is <n> days <id>',
            'Borrow for <n> days <id>']


def fit(lines):
    model = defaultdict(Counter)
    for line in lines:
        seq = ['<start>', *line.split(), '<end>']
        for a, b in zip(seq, seq[1:]):
            model[a][b] += 1
    return model


def decode(model, slots):
    token = '<start>'
    result = []
    for _ in range(20):
        token = model[token].most_common(1)[0][0]
        if token == '<end>':
            return ' '.join(result)
        result.append(slots.get(token, token))
    raise ValueError('no stop token')


def generate(p):
    """One trusted, serialized question and a single retrieved passage."""
    q, sep, row = p.partition('\nEvidence:\n')
    if not sep or '\n' in q or not q.startswith('Question: '):
        return 'unknown'
    match = re.fullmatch(r'(\[[A-Z]\d+\]) (.+)', row)
    if not match or not fields(q):
        return 'unknown'
    return decode(fit(PATTERNS), {'<n>': str(days(match[2])), '<id>': match[1]})


def verify(answer, ids):
    """Check the complete controlled claim against a prefiltered evidence set."""
    match = re.fullmatch(r'(?:The limit is|Borrow for) (\d+) days \[([A-Z]\d+)\]', answer)
    return bool(match and match[2] in ids and
                match[1] == str(days(TEXT[match[2]])))


def ask(q=Q, branch='North', day=TODAY, ids=BASE, limit=120):
    """Branch and date come from form fields. The text supplies only the item and intent."""
    if not branch:
        return 'clarify'
    item = fields(q)
    if not item or '\n' in q:
        return 'unknown'
    pool = eligible(ids, branch, item, day)
    if not pool:
        return 'unknown'
    if len({days(TEXT[k]) for k in pool}) > 1:
        return 'conflict ' + ' '.join(pool)
    docs = [TEXT[k] for k in pool]
    order = fuse(rank(pool, lexical(q, docs)), rank(pool, semantic(q, docs)))
    evidence = context(order[:1], limit)
    answer = generate(prompt(q, evidence))
    return answer if verify(answer, order[:1]) else 'unknown'


def metrics(gold, found, k):
    if not gold:
        return None
    hits = len(set(gold) & set(found[:k]))
    return int(hits > 0), hits / len(set(gold))


def version(ids):
    return json.dumps({k: ALL[k] for k in ids}, sort_keys=True)


def evaluate(rows):
    failures = []
    for label, args, expected in rows:
        actual = ask(**args)
        if actual != expected:
            failures.append((label, expected, actual))
    return failures
