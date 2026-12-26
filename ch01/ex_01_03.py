from desk import ask, TEXT
answer = ask()
key = answer.split()[-1].strip("[]")
print(answer)
print(TEXT[key])
