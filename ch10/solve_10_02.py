from desk import Q, context, prompt, generate
p = prompt(Q, context(["N1"]))
print(generate(p))
