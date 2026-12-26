from desk import chunks
s = "# Camera\nThree days."
_, a, b = chunks(s)[0]
print(s[a:b-1])
