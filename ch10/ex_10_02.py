from desk import Q, context, prompt, generate
p = prompt(Q, context(["N2"]))
print(generate(p))
