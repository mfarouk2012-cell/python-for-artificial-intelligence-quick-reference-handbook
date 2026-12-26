import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

import desk as d
from demo import CHECKS
from fixtures import REVIEW
import model


class DeskTests(unittest.TestCase):
    def test_unit(self):
        self.assertFalse(d.verify('The limit is 3 weeks [N2]', ['N2']))

    def test_bad_value(self):
        self.assertFalse(d.verify('The limit is 7 days [N2]', ['N2']))

    def test_invented(self):
        self.assertFalse(d.verify('The limit is 3 days [N9]', ['N2']))

    def test_tail(self):
        self.assertFalse(d.verify('The limit is 3 days [N2] extra', ['N2']))

    def test_budget(self):
        self.assertEqual(d.ask(limit=33), 'unknown')
        self.assertEqual(d.ask(limit=34), 'The limit is 3 days [N2]')

    def test_scores(self):
        self.assertEqual(d.lexical(d.Q), [0.879, 0.136, 0.0])
        self.assertEqual(d.lexical('Do you rent lenses?'), [0,0,0])

    def test_order(self):
        self.assertEqual(d.ask(ids=list(reversed(d.BASE))), 'The limit is 3 days [N2]')
        self.assertEqual(d.ask(ids=['N4','N2','N4']), 'conflict N2 N4')

    def test_date(self):
        with self.assertRaises(ValueError):
            d.valid('N1', '2026-02-29')

    def test_unknown_id(self):
        with self.assertRaises(KeyError):
            d.eligible(['missing'])

    def test_metadata(self):
        old = d.ALL['N2'].pop('item')
        try:
            with self.assertRaises(KeyError):
                d.eligible()
        finally:
            d.ALL['N2']['item'] = old

    def test_span(self):
        s = '# Gear\nThree days.\nException.'
        self.assertEqual(d.chunks(s), [('Gear',7,18),('Gear',19,29)])

    def test_vector(self):
        self.assertEqual(d.unit([0,0]), [0,0])
        with self.assertRaises(ValueError):
            d.dot([1], [1,2])

    def test_recall(self):
        self.assertEqual(d.metrics(['N2','N4'], ['N2','N2'], 2), (1,0.5))
        self.assertIsNone(d.metrics([],[],2))

    def test_trained(self):
        saved = json.loads((d.ROOT / 'vectors.json').read_text())
        self.assertEqual(model.build(), saved)
        for query in d.SMALL + [d.Q,'gear checkout','north fee','south camera']:
            self.assertEqual(d.encode(query), model.embed(query, saved))

    def test_wording(self):
        model2 = d.fit(['Borrow for <n> days <id>'])
        self.assertEqual(d.decode(model2, {'<n>':'3','<id>':'[N2]'}), 'Borrow for 3 days [N2]')

    def test_refresh(self):
        before = d.version(d.BASE)
        self.assertEqual(before, d.version(d.BASE[::-1]))
        self.assertNotEqual(before, d.version(['N1','N3','S1']))

    def test_empty(self):
        self.assertEqual(d.generate(''), 'unknown')
        self.assertEqual(d.lexical('words',[]), [])
        self.assertEqual(d.ask(''), 'unknown')


def example(module, expected):
    def run(self):
        result = subprocess.check_output([sys.executable, '-m', module], cwd=d.ROOT, text=True)
        self.assertEqual(result.rstrip(), expected)
    return run


def decision(args, expected):
    def run(self):
        self.assertEqual(d.ask(**args), expected)
    return run


for label, args, expected in CHECKS + REVIEW:
    setattr(DeskTests, 'test_case_' + label, decision(args, expected))
with (d.ROOT / 'index.csv').open(encoding='utf8', newline='') as stream:
    rows = list(csv.DictReader(stream))
    if len(rows) != 48:
        raise ValueError('Unexpected index length')
    for row in rows:
        for path, result in [('example','expected'), ('solution','result')]:
            name = row[path].removesuffix('.py').replace('/', '.')
            setattr(DeskTests, 'test_' + name.replace('.', '_'), example(name, row[result]))
