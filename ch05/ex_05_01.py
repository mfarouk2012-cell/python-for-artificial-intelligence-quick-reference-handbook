from desk import words, Q, TEXT
q = set(words(Q))
print(sorted(q & set(words(TEXT["N1"]))))
