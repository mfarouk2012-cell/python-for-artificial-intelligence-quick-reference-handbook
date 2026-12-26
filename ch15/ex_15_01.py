from desk import BASE, version
before = version(BASE)
print(before == version(BASE + ["N4"]))
