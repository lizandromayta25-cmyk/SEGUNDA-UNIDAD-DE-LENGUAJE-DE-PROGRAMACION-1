def evaluar_mezcla(z):
    # Modelo heterogéneo: C(z) = 60 / (z + 2)
    c = 60 / (z + 2)
    dc_dz = -60 / ((z + 2) ** 2)
    return c, dc_dz

umbral_homogeneidad = 0.05  # Tolerancia máxima de variación (g/L*cm)

for altura in [0, 2, 4, 10, 20]:
    conc, derivada = evaluar_mezcla(altura)
    estado = "Homogénea" if abs(derivada) < umbral_homogeneidad else "Heterogénea"
    print(f"z={altura:2d} cm | C={conc:5.2f} g/L | C'(z)={derivada:6.2f} | Estado: {estado}")
