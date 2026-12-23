import csv
import random
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


# =========================================================
# 1. LÓGICA DEL ALGORITMO (RECURSIÓN ANIDADA)
# =========================================================
def S(n):
    if n < 10:
        return n
    return S(S(n // 10) + (n % 10))


def generar_simulacion(n):
    """Ejecuta S(n) registrando la prueba de escritorio, la pila y el árbol."""
    pasos = []
    nodos = {}
    pila = []
    max_profundidad = 0
    casos_base = 0
    contador_id = [0]

    def trazar(actual, origen=""):
        nonlocal max_profundidad, casos_base

        paso_num = len(pasos) + 1
        llamada = f"S({actual}){origen}"

        nid = contador_id[0]
        contador_id[0] += 1

        if actual < 10:
            casos_base += 1
            pila.append({
                "titulo": llamada,
                "detalle": f"Caso base → devuelve {actual}",
                "tipo": "base"
            })
            max_profundidad = max(max_profundidad, len(pila))

            nodos[nid] = {
                "id": nid,
                "paso": paso_num,
                "titulo": f"S({actual})",
                "sub": origen.replace(" ← ", "") if origen else "Base",
                "tipo": "base",
                "retorno": actual,
                "hijos": []
            }

            pasos.append({
                "paso": paso_num,
                "llamada": llamada,
                "cond": "Sí",
                "div": "—",
                "mod": "—",
                "accion": f"Devuelve {actual}",
                "resultado": str(actual),
                "tipo": "base",
                "pila": [dict(frame) for frame in pila],
                "explicacion": (
                    f"Paso {paso_num}: Como {actual} < 10, se alcanza el CASO BASE. "
                    f"La llamada {llamada} termina inmediatamente y devuelve {actual}."
                )
            })

            pila.pop()
            return actual, nid

        cociente = actual // 10
        residuo = actual % 10
        accion = f"S(S({cociente}) + {residuo}) → Primero adentro"

        pila.append({
            "titulo": llamada,
            "detalle": f"Esperando S({cociente}) para sumar +{residuo}",
            "tipo": "esperar"
        })
        max_profundidad = max(max_profundidad, len(pila))

        nodos[nid] = {
            "id": nid,
            "paso": paso_num,
            "titulo": f"S({actual})",
            "sub": origen.replace(" ← ", "") if origen else "Inicio",
            "tipo": "esperar",
            "retorno": None,
            "hijos": []
        }

        pasos.append({
            "paso": paso_num,
            "llamada": llamada,
            "cond": "No",
            "div": str(cociente),
            "mod": str(residuo),
            "accion": accion,
            "resultado": "Esperar",
            "tipo": "esperar",
            "pila": [dict(frame) for frame in pila],
            "explicacion": (
                f"Paso {paso_num}: {actual} ≥ 10. Se divide en cociente {cociente} y residuo {residuo}. "
                f"{llamada} queda EN ESPERA mientras se resuelve primero la llamada interna S({cociente})."
            )
        })

        # 1) Llamada interna
        val_interno, id_interno = trazar(cociente)

        # Actualizamos el estado del marco en pila al volver de la interna
        pila[-1]["detalle"] = f"S({cociente})={val_interno} → llama a S({val_interno}+{residuo})"

        # 2) Llamada externa (anidada)
        nuevo_origen = f" ← {val_interno}+{residuo}"
        val_externo, id_externo = trazar(val_interno + residuo, nuevo_origen)

        nodos[nid]["hijos"] = [
            (id_interno, "interno"),
            (id_externo, f"ext: {val_interno}+{residuo}")
        ]
        nodos[nid]["retorno"] = val_externo

        pila.pop()
        return val_externo, nid

    resultado, root_id = trazar(n)

    # Marcar el último paso y nodo como resultado final
    if pasos:
        pasos[-1]["tipo"] = "final"
        pasos[-1]["pila"][-1]["tipo"] = "final"
        pasos[-1]["explicacion"] += f" ¡Se completa toda la recursión! Resultado final: {resultado}."
        for nodo in nodos.values():
            if nodo["paso"] == len(pasos):
                nodo["tipo"] = "final"

    return {
        "n": n,
        "resultado": resultado,
        "pasos": pasos,
        "nodos": nodos,
        "root_id": root_id,
        "max_profundidad": max_profundidad,
        "casos_base": casos_base,
    }


def cadena_verificacion(n):
    if n < 10:
        return f"{n} (un solo dígito)"
    partes = []
    actual = n
    while actual >= 10:
        digitos = [int(d) for d in str(actual)]
        suma = sum(digitos)
        partes.append(f"{' + '.join(map(str, digitos))} = {suma}")
        actual = suma
    return "  ⇒  ".join(partes)


# =========================================================
# 2. INTERFAZ GRÁFICA AVANZADA (TKINTER)
# =========================================================
class AppRecursionAnidada:
    # Paleta de colores (Dark Slate + Neón)
    BG = "#0B1120"
    PANEL = "#111827"
    CARD = "#1E293B"
    BORDER = "#334155"
    TXT = "#F8FAFC"
    MUTED = "#94A3B8"

    CIAN = "#38BDF8"
    MORADO = "#A855F7"
    VERDE = "#10B981"
    AMBAR = "#F59E0B"
    ROSA = "#F43F5E"

    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Recursión Anidada — Prueba de Escritorio & Pila")
        self.root.geometry("1220x740")
        self.root.minsize(1040, 640)
        self.root.configure(bg=self.BG)

        self.sim = None
        self.indice_actual = 0
        self.reproduciendo = False
        self.after_id = None

        self._configurar_estilos()
        self._construir_ui()
        self.cargar_numero(789, ver_todo=True)

    def _configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")

        # Notebook (Pestañas)
        style.configure("Dark.TNotebook", background=self.BG, borderwidth=0)
        style.configure(
            "Dark.TNotebook.Tab",
            background=self.CARD,
            foreground=self.MUTED,
            padding=[16, 8],
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
        )
        style.map(
            "Dark.TNotebook.Tab",
            background=[("selected", "#0284C7")],
            foreground=[("selected", "#FFFFFF")],
        )

        # Tabla Treeview
        style.configure(
            "Custom.Treeview",
            background=self.PANEL,
            foreground=self.TXT,
            fieldbackground=self.PANEL,
            rowheight=32,
            font=("Consolas", 10),
            borderwidth=0,
        )
        style.configure(
            "Custom.Treeview.Heading",
            background="#1E293B",
            foreground=self.CIAN,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        style.map("Custom.Treeview", background=[("selected", "#334155")])

    def _crear_boton(self, parent, texto, comando, bg="#1E293B", hover="#334155", fg="#FFFFFF", padx=12):
        btn = tk.Button(
            parent,
            text=texto,
            command=comando,
            bg=bg,
            fg=fg,
            activebackground=hover,
            activeforeground=fg,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=padx,
            pady=6,
            bd=0,
        )
        btn.bind("<Enter>", lambda e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
        return btn

    def _construir_ui(self):
        # ---------- ENCABEZADO ----------
        header = tk.Frame(self.root, bg=self.BG, padx=20, pady=12)
        header.pack(fill="x")

        izq_h = tk.Frame(header, bg=self.BG)
        izq_h.pack(side="left")

        tk.Label(
            izq_h,
            text="⚡ SIMULADOR DE RECURSIÓN ANIDADA",
            font=("Segoe UI", 17, "bold"),
            bg=self.BG,
            fg=self.CIAN,
        ).pack(anchor="w")

        tk.Label(
            izq_h,
            text="Algoritmo:  S(n) = n si n < 10   |   S( S(n // 10) + (n % 10) ) si n ≥ 10",
            font=("Consolas", 10),
            bg=self.BG,
            fg=self.MUTED,
        ).pack(anchor="w", pady=(2, 0))

        self.lbl_verif = tk.Label(
            header,
            text="",
            font=("Consolas", 11, "bold"),
            bg=self.CARD,
            fg=self.VERDE,
            padx=14,
            pady=8,
        )
        self.lbl_verif.pack(side="right")

        # ---------- BARRA DE CONTROLES ----------
        controles = tk.Frame(self.root, bg=self.PANEL, padx=14, pady=10, highlightbackground=self.BORDER, highlightthickness=1)
        controles.pack(fill="x", padx=20, pady=(0, 10))

        # Entrada de número
        tk.Label(controles, text="n =", font=("Consolas", 12, "bold"), bg=self.PANEL, fg=self.TXT).pack(side="left", padx=(0, 6))

        self.entry_n = tk.Entry(
            controles,
            font=("Consolas", 12, "bold"),
            width=12,
            bg=self.BG,
            fg=self.CIAN,
            insertbackground=self.CIAN,
            relief="flat",
            justify="center",
        )
        self.entry_n.pack(side="left", ipady=5, padx=(0, 8))
        self.entry_n.bind("<Return>", lambda e: self.ejecutar_entrada(ver_todo=False))

        self._crear_boton(controles, "▶ Animar", lambda: self.ejecutar_entrada(ver_todo=False), bg="#0284C7", hover="#0369A1").pack(side="left", padx=3)
        self._crear_boton(controles, "⚡ Ver Todo", lambda: self.ejecutar_entrada(ver_todo=True), bg="#7C3AED", hover="#6D28D9").pack(side="left", padx=3)

        # Separador visual
        tk.Frame(controles, bg=self.BORDER, width=2, height=26).pack(side="left", padx=10)

        # Controles de reproducción paso a paso
        self._crear_boton(controles, "⏮", self.ir_inicio, bg=self.CARD, hover="#334155", padx=8).pack(side="left", padx=2)
        self._crear_boton(controles, "◀ Paso", self.paso_anterior, bg=self.CARD, hover="#334155", padx=10).pack(side="left", padx=2)
        self.btn_play = self._crear_boton(controles, "⏯ Pausa/Play", self.alternar_play, bg="#059669", hover="#047857", padx=10)
        self.btn_play.pack(side="left", padx=2)
        self._crear_boton(controles, "Paso ▶", self.paso_siguiente, bg=self.CARD, hover="#334155", padx=10).pack(side="left", padx=2)

        # Velocidad
        tk.Label(controles, text="Vel:", font=("Segoe UI", 9), bg=self.PANEL, fg=self.MUTED).pack(side="left", padx=(10, 2))
        self.velocidad = tk.IntVar(value=750)
        tk.Scale(
            controles,
            from_=150,
            to=1500,
            orient="horizontal",
            variable=self.velocidad,
            length=85,
            showvalue=False,
            bg=self.PANEL,
            fg=self.CIAN,
            troughcolor=self.BG,
            highlightthickness=0,
        ).pack(side="left", padx=(0, 8))

        # Lado derecho: ejemplos rápidos y exportar
        self._crear_boton(controles, "💾 CSV", self.exportar_csv, bg="#D97706", hover="#B45309", padx=10).pack(side="right", padx=2)
        self._crear_boton(controles, "🎲 Azar", self.numero_aleatorio, bg="#334155", hover="#475569", padx=8).pack(side="right", padx=2)

        for ej in ("45678", "9999", "789"):
            self._crear_boton(
                controles, ej, lambda v=int(ej): self.cargar_numero(v, ver_todo=False),
                bg=self.BG, hover=self.CARD, fg=self.CIAN, padx=8
            ).pack(side="right", padx=2)

        tk.Label(controles, text="Ejemplos:", font=("Segoe UI", 9), bg=self.PANEL, fg=self.MUTED).pack(side="right", padx=(0, 4))

        # ---------- TARJETAS KPI ----------
        kpi_frame = tk.Frame(self.root, bg=self.BG)
        kpi_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.kpi_resultado = self._crear_kpi(kpi_frame, "RESULTADO FINAL", "—", self.VERDE)
        self.kpi_pasos = self._crear_kpi(kpi_frame, "PROGRESO DE PASOS", "0 / 0", self.CIAN)
        self.kpi_pila = self._crear_kpi(kpi_frame, "PROFUNDIDAD MÁX. PILA", "0 niveles", self.MORADO)
        self.kpi_bases = self._crear_kpi(kpi_frame, "CASOS BASE", "0", self.AMBAR)

        # ---------- BANNER DE EXPLICACIÓN EN VIVO ----------
        self.lbl_explicacion = tk.Label(
            self.root,
            text="Ingresa un número y presiona 'Animar' para observar cada llamada paso a paso.",
            font=("Segoe UI", 10, "bold"),
            bg="#172554",
            fg="#E0F2FE",
            anchor="w",
            padx=14,
            pady=8,
        )
        self.lbl_explicacion.pack(fill="x", padx=20, pady=(0, 10))

        # ---------- PESTAÑAS PRINCIPALES ----------
        self.tabs = ttk.Notebook(self.root, style="Dark.TNotebook")
        self.tabs.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        self._construir_tab_escritorio()
        self._construir_tab_arbol()
        self._construir_tab_codigo()

    def _crear_kpi(self, parent, titulo, valor, color):
        card = tk.Frame(parent, bg=self.CARD, padx=14, pady=8, highlightbackground=self.BORDER, highlightthickness=1)
        card.pack(side="left", fill="x", expand=True, padx=4)

        tk.Label(card, text=titulo, font=("Segoe UI", 8, "bold"), bg=self.CARD, fg=self.MUTED).pack(anchor="w")
        lbl_val = tk.Label(card, text=valor, font=("Segoe UI", 15, "bold"), bg=self.CARD, fg=color)
        lbl_val.pack(anchor="w", pady=(2, 0))
        return lbl_val

    def _construir_tab_escritorio(self):
        tab = tk.Frame(self.tabs, bg=self.BG, pady=8)
        self.tabs.add(tab, text="📋 Prueba de Escritorio y Pila")

        # Izquierda: Tabla
        frame_tabla = tk.Frame(tab, bg=self.PANEL, highlightbackground=self.BORDER, highlightthickness=1)
        frame_tabla.pack(side="left", fill="both", expand=True, padx=(0, 10))

        columnas = ("paso", "llamada", "cond", "div", "mod", "accion", "resultado")
        self.tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings", style="Custom.Treeview")

        specs = [
            ("paso", "Paso", 50, "center"),
            ("llamada", "Llamada", 145, "w"),
            ("cond", "¿n<10?", 68, "center"),
            ("div", "n//10", 65, "center"),
            ("mod", "n%10", 60, "center"),
            ("accion", "¿Qué hace?", 295, "w"),
            ("resultado", "Resultado", 90, "center"),
        ]
        for col, tit, ancho, align in specs:
            self.tabla.heading(col, text=tit)
            self.tabla.column(col, width=ancho, anchor=align)

        self.tabla.tag_configure("esperar", background="#2A2010", foreground=self.AMBAR)
        self.tabla.tag_configure("base", background="#0E2921", foreground=self.VERDE)
        self.tabla.tag_configure("final", background="#172554", foreground=self.CIAN)

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll_y.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        # Permitir hacer clic en cualquier fila para ver la pila de ese paso
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar_fila)

        # Derecha: Visualizador de Pila de Llamadas
        frame_pila = tk.Frame(tab, bg=self.PANEL, width=320, highlightbackground=self.BORDER, highlightthickness=1)
        frame_pila.pack(side="right", fill="y")
        frame_pila.pack_propagate(False)

        tk.Label(
            frame_pila,
            text="📚 PILA DE LLAMADAS (MEMORIA)",
            font=("Segoe UI", 10, "bold"),
            bg=self.CARD,
            fg=self.MORADO,
            pady=8,
        ).pack(fill="x")

        tk.Label(
            frame_pila,
            text="Arriba = llamada activa  |  Abajo = en espera",
            font=("Segoe UI", 8),
            bg=self.PANEL,
            fg=self.MUTED,
            pady=4,
        ).pack(fill="x")

        self.canvas_pila = tk.Canvas(frame_pila, bg=self.PANEL, highlightthickness=0)
        self.canvas_pila.pack(fill="both", expand=True, padx=10, pady=6)

    def _construir_tab_arbol(self):
        tab = tk.Frame(self.tabs, bg=self.BG, pady=8)
        self.tabs.add(tab, text="🌳 Árbol de Llamadas Anidadas")

        leyenda = tk.Frame(tab, bg=self.PANEL, pady=6, padx=12)
        leyenda.pack(fill="x", pady=(0, 6))

        for txt, col in [
            ("■ En espera (recursivo)", self.AMBAR),
            ("■ Caso base", self.VERDE),
            ("■ Resultado final", self.CIAN),
            ("── Izquierda: llamada interna S(n//10)", self.MORADO),
            ("── Derecha: llamada externa S(int + mod)", self.ROSA),
        ]:
            tk.Label(leyenda, text=txt, font=("Segoe UI", 9, "bold"), bg=self.PANEL, fg=col).pack(side="left", padx=10)

        contenedor = tk.Frame(tab, bg=self.PANEL, highlightbackground=self.BORDER, highlightthickness=1)
        contenedor.pack(fill="both", expand=True)

        self.canvas_arbol = tk.Canvas(contenedor, bg="#0F172A", highlightthickness=0)
        sx = ttk.Scrollbar(contenedor, orient="horizontal", command=self.canvas_arbol.xview)
        sy = ttk.Scrollbar(contenedor, orient="vertical", command=self.canvas_arbol.yview)
        self.canvas_arbol.configure(xscrollcommand=sx.set, yscrollcommand=sy.set)

        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")
        self.canvas_arbol.pack(side="left", fill="both", expand=True)

    def _construir_tab_codigo(self):
        tab = tk.Frame(self.tabs, bg=self.BG, pady=8)
        self.tabs.add(tab, text="💻 Algoritmo (Python & Pseudocódigo)")

        izq = tk.Frame(tab, bg=self.PANEL, highlightbackground=self.BORDER, highlightthickness=1)
        izq.pack(side="left", fill="both", expand=True, padx=(0, 8))

        tk.Label(izq, text="PSEUDOCÓDIGO DE CLASE", font=("Segoe UI", 10, "bold"), bg=self.CARD, fg=self.AMBAR, pady=8).pack(fill="x")
        pseudo = (
            "function S(n)\n"
            "    if n < 10 return n\n"
            "    Return <- S( S(n / 10) + (n % 10) )\n"
            "fin S\n\n"
            "/* Notas clave */\n"
            "- n / 10 : división entera (quita el último dígito)\n"
            "- n % 10 : residuo (obtiene el último dígito)\n"
            "- Es RECURSIÓN ANIDADA porque el argumento de la\n"
            "  llamada externa contiene otra llamada recursiva."
        )
        t1 = tk.Text(izq, bg=self.PANEL, fg="#FDE68A", font=("Consolas", 11), relief="flat", padx=16, pady=14)
        t1.insert("1.0", pseudo)
        t1.config(state="disabled")
        t1.pack(fill="both", expand=True)

        der = tk.Frame(tab, bg=self.PANEL, highlightbackground=self.BORDER, highlightthickness=1)
        der.pack(side="right", fill="both", expand=True, padx=(8, 0))

        tk.Label(der, text="IMPLEMENTACIÓN EN PYTHON", font=("Segoe UI", 10, "bold"), bg=self.CARD, fg=self.CIAN, pady=8).pack(fill="x")
        codigo = (
            "def S(n):\n"
            "    # Caso base: un solo dígito\n"
            "    if n < 10:\n"
            "        return n\n\n"
            "    # Caso recursivo anidado:\n"
            "    # 1. Resuelve primero S(n // 10)\n"
            "    # 2. Suma el último dígito (n % 10)\n"
            "    # 3. Vuelve a aplicar S(...) al resultado\n"
            "    return S(S(n // 10) + (n % 10))\n\n"
            "# Ejemplo:\n"
            "print(S(789))  # Salida: 6"
        )
        t2 = tk.Text(der, bg=self.PANEL, fg="#BAE6FD", font=("Consolas", 11), relief="flat", padx=16, pady=14)
        t2.insert("1.0", codigo)
        t2.config(state="disabled")
        t2.pack(fill="both", expand=True)

    # =========================================================
    # 3. CONTROL DE SIMULACIÓN Y RENDERIZADO
    # =========================================================
    def detener_animacion(self):
        self.reproduciendo = False
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def ejecutar_entrada(self, ver_todo=False):
        texto = self.entry_n.get().strip()
        if not texto.isdigit():
            messagebox.showwarning("Entrada inválida", "Ingresa un número entero positivo (ej. 789).")
            return
        if len(texto) > 10:
            messagebox.showwarning("Número muy grande", "Usa hasta 10 dígitos para mantener el árbol legible.")
            return
        self.cargar_numero(int(texto), ver_todo=ver_todo)

    def numero_aleatorio(self):
        valor = random.randint(100, 99999)
        self.cargar_numero(valor, ver_todo=False)

    def cargar_numero(self, n, ver_todo=False):
        self.detener_animacion()
        self.entry_n.delete(0, tk.END)
        self.entry_n.insert(0, str(n))

        self.sim = generar_simulacion(n)
        self.lbl_verif.config(text=f"Verificación: {cadena_verificacion(n)}")
        self.kpi_pila.config(text=f"{self.sim['max_profundidad']} niveles")
        self.kpi_bases.config(text=str(self.sim["casos_base"]))

        if ver_todo:
            self.indice_actual = len(self.sim["pasos"])
            self.actualizar_vistas()
        else:
            self.indice_actual = 1
            self.actualizar_vistas()
            self.reproduciendo = True
            self._programar_siguiente()

    def _programar_siguiente(self):
        if not self.reproduciendo or not self.sim:
            return
        if self.indice_actual < len(self.sim["pasos"]):
            self.after_id = self.root.after(self.velocidad.get(), self._avanzar_auto)
        else:
            self.reproduciendo = False

    def _avanzar_auto(self):
        self.after_id = None
        if not self.reproduciendo:
            return
        self.indice_actual += 1
        self.actualizar_vistas()
        self._programar_siguiente()

    def alternar_play(self):
        if not self.sim:
            return
        if self.reproduciendo:
            self.detener_animacion()
        else:
            if self.indice_actual >= len(self.sim["pasos"]):
                self.indice_actual = 1
                self.actualizar_vistas()
            self.reproduciendo = True
            self._programar_siguiente()

    def ir_inicio(self):
        if not self.sim:
            return
        self.detener_animacion()
        self.indice_actual = 1
        self.actualizar_vistas()

    def paso_anterior(self):
        if not self.sim:
            return
        self.detener_animacion()
        if self.indice_actual > 1:
            self.indice_actual -= 1
            self.actualizar_vistas()

    def paso_siguiente(self):
        if not self.sim:
            return
        self.detener_animacion()
        if self.indice_actual < len(self.sim["pasos"]):
            self.indice_actual += 1
            self.actualizar_vistas()

    def _al_seleccionar_fila(self, event):
        if self.reproduciendo or not self.sim:
            return
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0], "values")
        if valores:
            paso_sel = int(valores[0])
            paso_data = self.sim["pasos"][paso_sel - 1]
            self.lbl_explicacion.config(text=paso_data["explicacion"])
            self._dibujar_pila(paso_data["pila"])

    def actualizar_vistas(self):
        if not self.sim:
            return

        total = len(self.sim["pasos"])
        actual = self.sim["pasos"][self.indice_actual - 1]

        # Actualizar KPIs
        self.kpi_pasos.config(text=f"{self.indice_actual} / {total}")
        if self.indice_actual == total:
            self.kpi_resultado.config(text=f"S({self.sim['n']}) = {self.sim['resultado']}")
        else:
            self.kpi_resultado.config(text="Calculando...")

        # Explicación
        self.lbl_explicacion.config(text=actual["explicacion"])

        # Tabla hasta indice_actual
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        ultimo_id = None
        for p in self.sim["pasos"][:self.indice_actual]:
            ultimo_id = self.tabla.insert(
                "",
                "end",
                values=(p["paso"], p["llamada"], p["cond"], p["div"], p["mod"], p["accion"], p["resultado"]),
                tags=(p["tipo"],),
            )
        if ultimo_id:
            self.tabla.see(ultimo_id)

        # Dibujar Pila y Árbol
        self._dibujar_pila(actual["pila"])
        self._dibujar_arbol()

    def _dibujar_pila(self, pila):
        c = self.canvas_pila
        c.delete("all")

        ancho = 290
        alto_bloque = 56
        espacio = 10
        y = 14

        colores = {
            "esperar": ("#2A2010", self.AMBAR),
            "base": ("#0E2921", self.VERDE),
            "final": ("#172554", self.CIAN),
        }

        # Mostrar de arriba (tope de pila) hacia abajo (base de pila)
        for i, frame in enumerate(reversed(pila)):
            fondo, borde = colores.get(frame["tipo"], (self.CARD, self.CIAN))
            es_tope = (i == 0)

            c.create_rectangle(
                6, y, ancho, y + alto_bloque,
                fill=fondo,
                outline=borde,
                width=3 if es_tope else 1.5,
            )

            etiqueta = "▶ ACTIVA  " if es_tope else "⏸ EN ESPERA  "
            c.create_text(
                16, y + 17,
                text=f"{etiqueta}{frame['titulo']}",
                anchor="w",
                fill=borde,
                font=("Consolas", 10, "bold"),
            )
            c.create_text(
                16, y + 38,
                text=frame["detalle"],
                anchor="w",
                fill=self.TXT,
                font=("Segoe UI", 8),
            )
            y += alto_bloque + espacio

    def _dibujar_arbol(self):
        c = self.canvas_arbol
        c.delete("all")
        if not self.sim:
            return

        nodos = self.sim["nodos"]
        root_id = self.sim["root_id"]

        # Calcular ancho de cada subárbol para evitar superposiciones
        memo_ancho = {}

        def ancho_sub(nid):
            if nid in memo_ancho:
                return memo_ancho[nid]
            hijos = nodos[nid]["hijos"]
            w = 1 if not hijos else sum(ancho_sub(h_id) for h_id, _ in hijos)
            memo_ancho[nid] = w
            return w

        total_hojas = ancho_sub(root_id)
        ancho_total = max(1000, total_hojas * 150)

        pos = {}
        max_y = [120]

        def asignar(nid, x1, x2, nivel):
            cx = (x1 + x2) / 2
            cy = 55 + nivel * 105
            pos[nid] = (cx, cy)
            max_y[0] = max(max_y[0], cy + 90)
            hijos = nodos[nid]["hijos"]
            if hijos:
                total_w = sum(ancho_sub(h_id) for h_id, _ in hijos)
                cursor = x1
                for h_id, _ in hijos:
                    frac = (x2 - x1) * (ancho_sub(h_id) / total_w)
                    asignar(h_id, cursor, cursor + frac, nivel + 1)
                    cursor += frac

        asignar(root_id, 40, ancho_total - 40, 0)
        c.configure(scrollregion=(0, 0, ancho_total, max_y[0]))

        # 1) Dibujar aristas visibles hasta indice_actual
        for nid, nodo in nodos.items():
            if nodo["paso"] > self.indice_actual:
                continue
            x1, y1 = pos[nid]
            for idx, (h_id, etiqueta) in enumerate(nodo["hijos"]):
                if nodos[h_id]["paso"] > self.indice_actual:
                    continue
                x2, y2 = pos[h_id]
                color_linea = self.MORADO if idx == 0 else self.ROSA
                c.create_line(x1, y1 + 24, x2, y2 - 24, fill=color_linea, width=2.2, arrow=tk.LAST)
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                c.create_text(mx, my - 8, text=etiqueta, fill=color_linea, font=("Segoe UI", 8, "bold"))

        # 2) Dibujar nodos visibles
        colores = {
            "esperar": ("#2A2010", self.AMBAR),
            "base": ("#0E2921", self.VERDE),
            "final": ("#172554", self.CIAN),
        }

        for nid, nodo in nodos.items():
            if nodo["paso"] > self.indice_actual:
                continue
            cx, cy = pos[nid]
            fondo, borde = colores[nodo["tipo"]]
            es_actual = (nodo["paso"] == self.indice_actual)

            rw, rh = 58, 25
            c.create_oval(
                cx - rw, cy - rh, cx + rw, cy + rh,
                fill=fondo,
                outline="#FFFFFF" if es_actual else borde,
                width=3.2 if es_actual else 2,
            )

            # Badge con número de paso
            c.create_oval(cx - rw - 6, cy - rh - 6, cx - rw + 16, cy - rh + 16, fill=borde, outline=self.BG)
            c.create_text(cx - rw + 5, cy - rh + 5, text=str(nodo["paso"]), fill="#0B1120", font=("Segoe UI", 8, "bold"))

            # Texto del nodo
            c.create_text(cx, cy - 6, text=nodo["titulo"], fill=self.TXT, font=("Consolas", 10, "bold"))
            sub = f"ret: {nodo['retorno']}" if nodo["tipo"] in ("base", "final") else nodo["sub"]
            c.create_text(cx, cy + 10, text=sub, fill=borde, font=("Segoe UI", 8, "bold"))

    def exportar_csv(self):
        if not self.sim:
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivo CSV (Excel)", "*.csv")],
            initialfile=f"prueba_escritorio_S_{self.sim['n']}.csv",
            title="Guardar prueba de escritorio",
        )
        if not ruta:
            return
        try:
            with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["Paso", "Llamada", "¿n < 10?", "n // 10", "n % 10", "¿Qué hace?", "Resultado"])
                for p in self.sim["pasos"]:
                    writer.writerow([p["paso"], p["llamada"], p["cond"], p["div"], p["mod"], p["accion"], p["resultado"]])
            messagebox.showinfo("Exportado", f"Prueba de escritorio guardada en:\n{ruta}")
        except OSError as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AppRecursionAnidada(root)
    root.mainloop()
