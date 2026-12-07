grid = [
    [13, 5, 3],
    [9, 5, 6],
    [12, 5, 7],
]

for fila in grid:
    letras = []
    for numero in fila:
        letras.append(format(numero, "X"))
    print("".join(letras))
    print(fila)
print(grid)