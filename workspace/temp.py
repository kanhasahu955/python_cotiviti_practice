n = 10
# TODO: replace the loop with a single list comprehension
out = []
for x in range(n + 1):
    if x % 2 == 0:
        out.append(x * x)
print(out)
