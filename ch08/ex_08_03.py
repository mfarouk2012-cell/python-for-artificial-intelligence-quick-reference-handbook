from desk import BASE, eligible, ask
ids = BASE + ["N4"]
print(eligible(ids)[:1])
print(ask(ids=ids))
