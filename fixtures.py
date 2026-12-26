"""Frozen examples. REVIEW is separate from the opening demonstration."""
RECORDED = 'The limit is 3 days [N2]'
REVIEW = [
    ('stand', {'q':'Tripod loan duration?'}, 'The limit is 5 days [N3]'),
    ('early', {'day':'2025-12-31'}, 'unknown'),
    ('east', {'branch':'East'}, 'unknown'),
    ('dual', {'q':'Camera and tripod duration?'}, 'unknown'),
    ('window', {'ids':['N4','N2'], 'day':'2026-05-09'}, RECORDED),
    ('first-day', {'ids':['N4','N2'], 'day':'2026-05-10'}, 'conflict N2 N4'),
    ('empty', {'ids':[]}, 'unknown'),
    ('blank', {'branch':''}, 'clarify'),
]
