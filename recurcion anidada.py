import tkinter as tk
from tkinter import ttk, messagebox


# 1. Función pura con recursión anidada
def S(n):
    if n < 10:
        return n
    return S(S(n // 10) + (n % 10))


# 2. Función que genera los pasos de la prueba de escritorio
def generar_traza(n):
    filas = []

    def S_traza(actual, origen=""):
        paso = len(filas) + 1
        llamada = f"S({actual}){origen}"

        if actual < 10:
            filas.append((
                paso,
                llamada,
                "Sí",
                "—",
                "—",
                f"Devuelve {actual}",
                str(actual),
                "base"
            ))
            return actual

        cociente = actual // 10
        residuo = actual % 10
        accion = f"S(S({cociente}) + {residuo}) → Primero adentro"

        filas.append((
            paso,
            llamada,
            "No",
            str(cociente),
            str(residuo),
            accion,
            "Esperar",
            "esperar"
        ))

        interno = S_traza(cociente)
        nuevo_origen = f" ← {interno}+{residuo}"
        return S_traza(interno + residuo, nuevo_origen)

    resultado = S_traza(n)
    if filas:
        # Marcar la última fila con color destacado de resultado final
        ultima = list(filas[-1])
        ultima[7] = "final"
        filas[-1] = tuple(ultima)

    return resultado, filas


def cadena_verificacion(n):
    if n < 10:
        return f"{n} (ya tiene un solo dígito)"
    pasos = []
    actual = n
    while actual >= 10:
        digitos = [int(d) for d in str(actual)]
        suma = sum(digitos)
        pasos.append(f"{' + '.join(map(str, digitos))} = {suma}")
        actual = suma
    return "   ⇒   ".join(pasos)


# --- INTERFAZ GRÁFICA ---
BG_FONDO = "#0F172A"
BG_TARJETA = "#1E293B"
TXT_PRINCIPAL = "#F8FAFC"
TXT_SECUNDARIO = "#94A3B8"
ACENTO_CIAN = "#38BDF8"
ACENTO_VERDE = "#34D399"
ACENTO_AMBAR = "#FBBF24"

root = tk.Tk()
root.title("Recursión Anidada — Prueba de Escritorio")
root.geometry("980x600")
root.configure(bg=BG_FONDO)

# Encabezado
header = tk.Frame(root, bg=BG_FONDO, pady=15)
header.pack(fill="x", padx=20)

tk.Label(
    header,
    text="RECURSIÓN ANIDADA: S(n) = S( S(n // 10) + (n % 10) )",
    font=("Segoe UI", 16, "bold"),
    bg=BG_FONDO,
    fg=ACENTO_CIAN
).pack(anchor="w")

tk.Label(
    header,
    text="Suma recursiva de dígitos hasta obtener un número de una sola cifra",
    font=("Segoe UI", 10),
    bg=BG_FONDO,
    fg=TXT_SECUNDARIO
).pack(anchor="w", pady=(2, 0))

# Panel de entrada
panel_control = tk.Frame(root, bg=BG_TARJETA, padx=15, pady=12)
panel_control.pack(fill="x", padx=20, pady=(0, 12))

tk.Label(
    panel_control,
    text="Ingrese n:",
    font=("Segoe UI", 11, "bold"),
    bg=BG_TARJETA,
    fg=TXT_PRINCIPAL
).pack(side="left", padx=(0, 10))

entrada_n = tk.Entry(
    panel_control,
    font=("Consolas", 12, "bold"),
    width=14,
    bg="#0F172A",
    fg=ACENTO_CIAN,
    insertbackground=ACENTO_CIAN,
    relief="flat",
    justify="center"
)
entrada_n.insert(0, "789")
entrada_n.pack(side="left", ipady=5, padx=(0, 12))

# Leyenda de colores
leyenda = tk.Frame(panel_control, bg=BG_TARJETA)
leyenda.pack(side="right")

for texto, color in [("● En espera", ACENTO_AMBAR), ("● Caso base", ACENTO_VERDE), ("● Resultado final", ACENTO_CIAN)]:
    tk.Label(
        leyenda, text=texto, font=("Segoe UI", 9, "bold"),
        bg=BG_TARJETA, fg=color
    ).pack(side="left", padx=8)

# Tabla (Treeview)
frame_tabla = tk.Frame(root, bg=BG_FONDO)
frame_tabla.pack(fill="both", expand=True, padx=20, pady=(0, 12))

style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Tabla.Treeview",
    background=BG_TARJETA,
    foreground=TXT_PRINCIPAL,
    fieldbackground=BG_TARJETA,
    rowheight=32,
    font=("Consolas", 10),
    borderwidth=0
)
style.configure(
    "Tabla.Treeview.Heading",
    background="#334155",
    foreground=ACENTO_CIAN,
    font=("Segoe UI", 10, "bold"),
    relief="flat"
)
style.map("Tabla.Treeview", background=[("selected", "#475569")])

columnas = ("paso", "llamada", "cond", "div", "mod", "accion", "resultado")
tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings", style="Tabla.Treeview")

encabezados = [
    ("paso", "Paso", 55, "center"),
    ("llamada", "Llamada", 150, "w"),
    ("cond", "¿n < 10?", 80, "center"),
    ("div", "n // 10", 75, "center"),
    ("mod", "n % 10", 75, "center"),
    ("accion", "¿Qué hace?", 340, "w"),
    ("resultado", "Resultado", 110, "center")
]

for col, titulo, ancho, alineacion in encabezados:
    tabla.heading(col, text=titulo)
    tabla.column(col, width=ancho, anchor=alineacion)

# Colores por tipo de fila
tabla.tag_configure("esperar", background="#2B2313", foreground=ACENTO_AMBAR)
tabla.tag_configure("base", background="#112A22", foreground=ACENTO_VERDE)
tabla.tag_configure("final", background="#172554", foreground=ACENTO_CIAN)

scroll = ttk.Scrollbar(frame_tabla, orient="vertical", command=tabla.yview)
tabla.configure(yscrollcommand=scroll.set)
tabla.pack(side="left", fill="both", expand=True)
scroll.pack(side="right", fill="y")

# Panel inferior de resultado
panel_resultado = tk.Frame(root, bg=BG_TARJETA, padx=15, pady=12)
panel_resultado.pack(fill="x", padx=20, pady=(0, 18))

lbl_resultado = tk.Label(
    panel_resultado,
    text="",
    font=("Segoe UI", 13, "bold"),
    bg=BG_TARJETA,
    fg=ACENTO_VERDE
)
lbl_resultado.pack(side="left")

lbl_verif = tk.Label(
    panel_resultado,
    text="",
    font=("Consolas", 11),
    bg=BG_TARJETA,
    fg=TXT_SECUNDARIO
)
lbl_verif.pack(side="right")


def ejecutar(event=None):
    texto = entrada_n.get().strip()
    if not texto.isdigit():
        messagebox.showwarning("Dato inválido", "Ingresa un número entero positivo (ej. 789).")
        return

    n = int(texto)
    for item in tabla.get_children():
        tabla.delete(item)

    res_traza, filas = generar_traza(n)
    res_puro = S(n)

    for fila in filas:
        tabla.insert("", "end", values=fila[:7], tags=(fila[7],))

    lbl_resultado.config(text=f"Resultado final: S({n}) = {res_puro}")
    lbl_verif.config(text=f"Verificación: {cadena_verificacion(n)}")


btn_ejecutar = tk.Button(
    panel_control,
    text="▶ Ejecutar Prueba",
    font=("Segoe UI", 10, "bold"),
    bg="#0284C7",
    fg="white",
    activebackground="#0369A1",
    activeforeground="white",
    relief="flat",
    cursor="hand2",
    padx=14,
    pady=5,
    command=ejecutar
)
btn_ejecutar.pack(side="left")

entrada_n.bind("<Return>", ejecutar)

# Ejecutar automáticamente con el ejemplo 789 al abrir
ejecutar()
root.mainloop()
