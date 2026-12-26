from desk import chunks
s = "# Gear\nThree days.\nFriday only: one day."
rows = chunks(s)
print(s[rows[0][1]:rows[-1][2]])
