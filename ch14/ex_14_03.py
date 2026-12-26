from desk import eligible, verify
a = "The limit is 7 days [N1]"
pool = eligible(day="2026-05-15")
print(verify(a, pool))
