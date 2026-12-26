from desk import version, ask
cache = {version(["N2"]): ask(ids=["N2"])}
ids = []
print(cache.get(version(ids), "miss"))
