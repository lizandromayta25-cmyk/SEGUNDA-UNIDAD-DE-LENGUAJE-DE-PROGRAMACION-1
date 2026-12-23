import os
import tkinter as tk
from io import BytesIO
from tkinter import messagebox, ttk
from urllib.error import URLError
from urllib.request import urlopen

try:
    from PIL import Image, ImageTk
    PIL_DISPONIBLE = True
except ImportError:
    PIL_DISPONIBLE = False

POKE_NOMBRES = {
    0: "Bulbasaur",
    1: "Ivysaur",
    2: "Venusaur",
    3: "Charmander",
    4: "Charmeleon",
    5: "Charizard",
    6: "Squirtle",
    7: "Wartortle",
    8: "Blastoise",
    9: "Eevee",
    10: "Vaporeon",
    11: "Jolteon",
    12: "Flareon",
    13: "Mewtwo",
    14: "Deoxys",
}

ICON_URLS = {
    "0": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/1.png",
    "1": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/2.png",
    "2": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/3.png",
    "3": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/4.png",
    "4": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/5.png",
    "5": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/6.png",
    "6": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/7.png",
    "7": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/8.png",
    "8": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/9.png",
    "9": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/133.png",
    "10": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/134.png",
    "13": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/150.png",
    "14": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/386.png",
    "pokeball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/poke-ball.png",
    "prof": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/icons/professor-oak.png",
}

ICON_DIR = "temp_poke_icons"


def descargar_iconos():
    if not PIL_DISPONIBLE:
        return
    if not os.path.exists(ICON_DIR):
        os.makedirs(ICON_DIR)
    for name, url in ICON_URLS.items():
        filepath = os.path.join(ICON_DIR, f"{name}.png")
        if not os.path.exists(filepath):
            try:
                with urlopen(url, timeout=6) as resp:
                    data = resp.read()
                img = Image.open(BytesIO(data))
                if name in ["pokeball", "prof"]:
                    img.thumbnail((56, 56), Image.Resampling.LANCZOS)
                else:
                    img.thumbnail((84, 84), Image.Resampling.LANCZOS)
                img.save(filepath)
            except (URLError, Exception):
                pass


def fibo_rec(n: int) -> int:
    if n <= 1:
        return n
    return fibo_rec(n - 1) + fibo_rec(n - 2)


def contar_llamadas_rec(n: int) -> int:
    if n <= 1:
        return 1
    return 1 + contar_llamadas_rec(n - 1) + contar_llamadas_rec(n - 2)


def construir_prueba_escritorio(n: int) -> list[dict]:
    valores = {}
    filas = []
    for i in range(min(n + 1, 15)):
        if i == 0:
            val = 0
            expresion = "fibo(0)"
            desglose = "Caso Base -> 0"
        elif i == 1:
            val = 1
            expresion = "fibo(1)"
            desglose = "Caso Base -> 1"
        else:
            v1 = valores[i - 1]
            v2 = valores[i - 2]
            val = v1 + v2
            expresion = f"fibo({i})"
            desglose = f"fibo({i-1}) + fibo({i-2}) = {v1} + {v2}"

        valores[i] = val
        serie_parcial = ", ".join(str(valores[k]) for k in range(i + 1))
        llamadas = contar_llamadas_rec(i)
        pokemon = POKE_NOMBRES.get(i, f"Espécimen #{i}")

        filas.append({
            "pos": i,
            "pokemon": pokemon,
            "expresion": expresion,
            "desglose": desglose,
            "valor": val,
            "llamadas": llamadas,
            "serie_parcial": serie_parcial,
        })
    return filas


class AppFibonacciPokemon:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Centro de Investigación Evolutiva — Pokédex Fibonacci")
        self.root.geometry("1220x820")
        self.root.minsize(1020, 680)
        self.root.configure(bg="#f5f5f7")

        self.filas: list[dict] = []
        self.paso_actual: int = -1
        self.reproduciendo: bool = False
        self.after_id = None
        self.canvas_icons = []

        self.poke_images = {}
        if PIL_DISPONIBLE:
            for name in ICON_URLS.keys():
                filepath = os.path.join(ICON_DIR, f"{name}.png")
                if os.path.exists(filepath):
                    try:
                        self.poke_images[name] = tk.PhotoImage(file=filepath)
                    except Exception:
                        pass

        self._configurar_estilos()
        self._construir_interfaz()
        self._generar_serie()

    def _configurar_estilos(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")

        self.COLOR_PRIMARIO = "#cc0000"
        self.COLOR_SECUNDARIO = "#3b4cca"
        self.COLOR_ACENTO = "#ffde00"
        self.COLOR_FONDO = "#f5f5f7"
        self.COLOR_TEXTO = "#212121"
        self.COLOR_TEXTO_LIGHT = "#f8fafc"

        style.configure("TFrame", background=self.COLOR_FONDO)
        style.configure("Card.TFrame", background="#ffffff", relief="flat")

        style.configure(
            "Title.TLabel",
            background=self.COLOR_PRIMARIO,
            foreground=self.COLOR_TEXTO_LIGHT,
            font=("Segoe UI", 17, "bold"),
            padding=(10, 6),
        )
        style.configure(
            "Sub.TLabel",
            background="#ffffff",
            foreground="#555555",
            font=("Segoe UI", 10),
            padding=(5, 2),
        )
        style.configure(
            "CardTitle.TLabel",
            background="#ffffff",
            foreground=self.COLOR_SECUNDARIO,
            font=("Segoe UI", 11, "bold"),
            padding=(4, 2),
        )
        style.configure(
            "Info.TLabel",
            background="#ffffff",
            foreground=self.COLOR_TEXTO,
            font=("Segoe UI", 10),
            padding=(4, 1),
        )
        style.configure(
            "Mono.TLabel",
            background="#ffffff",
            foreground="#1e293b",
            font=("Consolas", 9, "bold"),
            padding=(4, 2),
        )
        style.configure(
            "Accent.TButton",
            background=self.COLOR_PRIMARIO,
            foreground=self.COLOR_TEXTO_LIGHT,
            font=("Segoe UI", 10, "bold"),
            padding=(10, 4),
        )
        style.map("Accent.TButton", background=[("active", "#a40000")])

        style.configure(
            "Sec.TButton",
            background="#e0e0e0",
            foreground=self.COLOR_TEXTO,
            font=("Segoe UI", 10),
            padding=(8, 4),
        )
        style.map("Sec.TButton", background=[("active", "#cccccc")])

        style.configure(
            "Treeview",
            background="#ffffff",
            foreground="#000000",
            fieldbackground="#ffffff",
            rowheight=27,
            font=("Consolas", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=self.COLOR_SECUNDARIO,
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "Treeview",
            background=[("selected", self.COLOR_ACENTO)],
            foreground=[("selected", "#000000")],
        )

    def _construir_interfaz(self):
        header_frame = ttk.Frame(self.root, style="Card.TFrame")
        header_frame.pack(fill="x", padx=16, pady=(12, 6))

        head_container = ttk.Frame(header_frame, style="Card.TFrame")
        head_container.pack(fill="x", padx=10, pady=6)

        if "prof" in self.poke_images:
            ttk.Label(head_container, image=self.poke_images["prof"], style="Card.TFrame").pack(
                side="left", padx=(0, 10)
            )

        head_text_container = ttk.Frame(head_container, style="Card.TFrame")
        head_text_container.pack(side="left", fill="both", expand=True)

        ttk.Label(
            head_text_container,
            text="Centro de Investigación de la Evolución Pokémon",
            style="Title.TLabel",
            wraplength=880,
        ).pack(anchor="w", pady=(0, 2))
        ttk.Label(
            head_text_container,
            text="Simulación Recursiva de la Serie Fibonacci: fibo(0)=0, fibo(1)=1, fibo(n)=fibo(n-1)+fibo(n-2)",
            style="Sub.TLabel",
        ).pack(anchor="w")

        ctrl_card = ttk.Frame(self.root, style="Card.TFrame", padding=10)
        ctrl_card.pack(fill="x", padx=16, pady=(2, 8))

        ctrl_grid_frame = ttk.Frame(ctrl_card, style="Card.TFrame")
        ctrl_grid_frame.pack(fill="x")

        input_container = ttk.Frame(ctrl_grid_frame, style="Card.TFrame")
        input_container.pack(side="left", padx=8, pady=2)
        ttk.Label(
            input_container, text="Posición máxima n (0 - 14):", style="CardTitle.TLabel"
        ).pack(anchor="w")
        self.entry_n = tk.Entry(
            input_container,
            width=10,
            font=("Segoe UI", 11),
            bg="#f0f0f0",
            fg="#000000",
            insertbackground="#000000",
            justify="center",
            relief="solid",
            bd=1,
        )
        self.entry_n.insert(0, "8")
        self.entry_n.pack(anchor="w", pady=(3, 0))
        self.entry_n.bind("<Return>", lambda _e: self._generar_serie())

        btn_container = ttk.Frame(ctrl_grid_frame, style="Card.TFrame")
        btn_container.pack(side="left", fill="both", expand=True, padx=14)

        row1 = ttk.Frame(btn_container, style="Card.TFrame")
        row1.pack(fill="x", pady=(0, 4))
        ttk.Button(row1, text="◀◀ Inicio", style="Sec.TButton", command=self._reiniciar).pack(
            side="left", padx=4
        )
        ttk.Button(row1, text="◀ Paso Ant.", style="Sec.TButton", command=self._paso_anterior).pack(
            side="left", padx=4
        )
        ttk.Button(row1, text="Paso Sig. ▶", style="Accent.TButton", command=self._siguiente_paso).pack(
            side="left", padx=4
        )

        row2 = ttk.Frame(btn_container, style="Card.TFrame")
        row2.pack(fill="x")
        self.btn_play = ttk.Button(
            row2, text="▶ Reproducción Automática", style="Sec.TButton", command=self._toggle_play
        )
        self.btn_play.pack(side="left", padx=4)
        ttk.Button(row2, text="Ver Serie Completa", style="Sec.TButton", command=self._mostrar_todo).pack(
            side="left", padx=4
        )
        ttk.Button(
            row2, text="🔄 Nueva Investigación", style="Accent.TButton", command=self._generar_serie
        ).pack(side="left", padx=4)

        paned = ttk.PanedWindow(self.root, orient="horizontal", style="TFrame")
        paned.pack(fill="both", expand=True, padx=16, pady=(2, 12))

        left_card = ttk.Frame(paned, style="Card.TFrame", padding=10)
        paned.add(left_card, weight=1)

        ttk.Label(
            left_card, text="Análisis Evolutivo Visual (Gráfica de Barras)", style="CardTitle.TLabel"
        ).pack(anchor="w")

        self.canvas = tk.Canvas(
            left_card,
            bg="#f8fafc",
            highlightthickness=1,
            highlightbackground="#cbd5e1",
            height=290,
        )
        self.canvas.pack(fill="both", expand=True, pady=(6, 8))
        self.canvas.bind("<Configure>", lambda _e: self._dibujar_grafica())

        info_panel = ttk.Frame(left_card, style="Card.TFrame")
        info_panel.pack(fill="x", pady=(2, 0))

        self.detalle_poke_container = ttk.Frame(info_panel, style="Card.TFrame")
        self.detalle_poke_container.pack(side="left", fill="y", padx=(0, 10))

        text_info_box = ttk.Frame(info_panel, style="Card.TFrame")
        text_info_box.pack(side="left", fill="both", expand=True)

        self.lbl_paso_titulo = ttk.Label(text_info_box, text="—", style="CardTitle.TLabel")
        self.lbl_paso_titulo.pack(anchor="w")
        self.lbl_paso_detalle = ttk.Label(
            text_info_box, text="Esperando inicio...", style="Info.TLabel", wraplength=450
        )
        self.lbl_paso_detalle.pack(anchor="w")
        self.lbl_serie_acumulada = ttk.Label(
            text_info_box,
            text="Serie: [ ]",
            style="Mono.TLabel",
            wraplength=450,
        )
        self.lbl_serie_acumulada.pack(anchor="w", pady=(2, 0))

        right_card = ttk.Frame(paned, style="Card.TFrame", padding=10)
        paned.add(right_card, weight=1)

        ttk.Label(
            right_card, text="Bitácora de Investigación (Prueba de Escritorio)", style="CardTitle.TLabel"
        ).pack(anchor="w", pady=(0, 6))

        columnas = ("pos", "pokemon", "expresion", "desglose", "valor", "llamadas")
        self.tabla = ttk.Treeview(
            right_card, columns=columnas, show="headings", selectmode="browse", height=14
        )
        self.tabla.heading("pos", text="Nivel")
        self.tabla.heading("pokemon", text="Pokémon")
        self.tabla.heading("expresion", text="Función")
        self.tabla.heading("desglose", text="Cálculo")
        self.tabla.heading("valor", text="Valor")
        self.tabla.heading("llamadas", text="Llam.")

        self.tabla.column("pos", width=55, anchor="center")
        self.tabla.column("pokemon", width=105, anchor="w")
        self.tabla.column("expresion", width=85, anchor="center")
        self.tabla.column("desglose", width=215, anchor="w")
        self.tabla.column("valor", width=65, anchor="e")
        self.tabla.column("llamadas", width=65, anchor="center")

        scrollbar = ttk.Scrollbar(right_card, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tabla.bind("<<TreeviewSelect>>", self._on_seleccion_tabla)

    def _pausar_si_reproduce(self):
        self.reproduciendo = False
        self.btn_play.configure(text="▶ Reproducción Automática")
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _generar_serie(self):
        self._pausar_si_reproduce()
        texto = self.entry_n.get().strip()
        try:
            n = int(texto)
            if n < 0 or n > 14:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "¡Error Crítico de la Pokédex!",
                "Por favor, introduce un número entero entre 0 y 14.",
            )
            self.entry_n.delete(0, "end")
            self.entry_n.insert(0, "8")
            return

        self.filas = construir_prueba_escritorio(n)
        self.paso_actual = 0
        self._actualizar_vista()

    def _reiniciar(self):
        self._pausar_si_reproduce()
        if self.filas:
            self.paso_actual = 0
            self._actualizar_vista()

    def _mostrar_todo(self):
        self._pausar_si_reproduce()
        if self.filas:
            self.paso_actual = len(self.filas) - 1
            self._actualizar_vista()

    def _paso_anterior(self):
        self._pausar_si_reproduce()
        if self.filas and self.paso_actual > 0:
            self.paso_actual -= 1
            self._actualizar_vista()

    def _siguiente_paso(self):
        if not self.filas:
            return
        if self.paso_actual < len(self.filas) - 1:
            self.paso_actual += 1
            self._actualizar_vista()
        else:
            self._pausar_si_reproduce()

    def _toggle_play(self):
        if not self.filas:
            return
        if self.reproduciendo:
            self._pausar_si_reproduce()
        else:
            if self.paso_actual >= len(self.filas) - 1:
                self.paso_actual = 0
            self.reproduciendo = True
            self.btn_play.configure(text="⏸ Pausar Evolución")
            self._tick_auto()

    def _tick_auto(self):
        if not self.reproduciendo:
            return
        if self.paso_actual < len(self.filas) - 1:
            self.paso_actual += 1
            self._actualizar_vista()
            self.after_id = self.root.after(850, self._tick_auto)
        else:
            self._pausar_si_reproduce()

    def _on_seleccion_tabla(self, _event):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        idx = int(seleccion[0])
        if 0 <= idx < len(self.filas) and idx != self.paso_actual:
            self._pausar_si_reproduce()
            self.paso_actual = idx
            self._actualizar_panel_texto_y_grafica()

    def _actualizar_vista(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        for idx in range(self.paso_actual + 1):
            f = self.filas[idx]
            self.tabla.insert(
                "",
                "end",
                iid=str(idx),
                values=(
                    f["pos"],
                    f["pokemon"],
                    f["expresion"],
                    f["desglose"],
                    f["valor"],
                    f["llamadas"],
                ),
            )

        if self.filas:
            iid_actual = str(self.paso_actual)
            self.tabla.selection_set(iid_actual)
            self.tabla.see(iid_actual)

        self._actualizar_panel_texto_y_grafica()

    def _dibujar_pokeball_canvas(self, cx: float, cy: float, r: float = 12):
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#ffffff", outline="#1e293b", width=2)
        self.canvas.create_arc(
            cx - r, cy - r, cx + r, cy + r, start=0, extent=180, fill="#cc0000", outline="#1e293b", width=2
        )
        self.canvas.create_line(cx - r, cy, cx + r, cy, fill="#1e293b", width=2)
        self.canvas.create_oval(cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32, fill="#ffffff", outline="#1e293b", width=2)

    def _actualizar_panel_texto_y_grafica(self):
        if not self.filas:
            return
        actual = self.filas[self.paso_actual]

        self.lbl_paso_titulo.configure(
            text=f"Nivel i = {actual['pos']} — {actual['pokemon']}"
        )
        self.lbl_paso_detalle.configure(
            text=(
                f"{actual['expresion']} = {actual['valor']}  |  "
                f"Cálculo: {actual['desglose']}  |  "
                f"Llamadas recursivas: {actual['llamadas']}"
            )
        )
        self.lbl_serie_acumulada.configure(
            text=f"Serie hasta i={actual['pos']}: [{actual['serie_parcial']}]"
        )

        for widget in self.detalle_poke_container.winfo_children():
            widget.destroy()

        poke_key = str(actual["pos"])
        if poke_key in self.poke_images:
            ttk.Label(
                self.detalle_poke_container, image=self.poke_images[poke_key], style="Card.TFrame"
            ).pack()
        elif "pokeball" in self.poke_images:
            ttk.Label(
                self.detalle_poke_container,
                image=self.poke_images["pokeball"],
                style="Card.TFrame",
            ).pack(pady=10)
        else:
            mini_c = tk.Canvas(
                self.detalle_poke_container, width=54, height=54, bg="#ffffff", highlightthickness=0
            )
            mini_c.pack(pady=4)
            mini_c.create_oval(7, 7, 47, 47, fill="#ffffff", outline="#1e293b", width=2)
            mini_c.create_arc(7, 7, 47, 47, start=0, extent=180, fill="#cc0000", outline="#1e293b", width=2)
            mini_c.create_line(7, 27, 47, 27, fill="#1e293b", width=2)
            mini_c.create_oval(20, 20, 34, 34, fill="#ffffff", outline="#1e293b", width=2)

        self._dibujar_grafica()

    def _dibujar_grafica(self):
        self.canvas.delete("all")
        self.canvas_icons.clear()
        if not self.filas:
            return

        w = max(self.canvas.winfo_width(), 320)
        h = max(self.canvas.winfo_height(), 230)

        pad_left, pad_right, pad_top, pad_bottom = 52, 24, 24, 72
        plot_w = max(w - pad_left - pad_right, 60)
        plot_h = max(h - pad_top - pad_bottom, 50)

        x0, y0 = pad_left, h - pad_bottom
        x1, y1 = w - pad_right, pad_top
        self.canvas.create_line(x0, y0, x1, y0, fill=self.COLOR_SECUNDARIO, width=2)
        self.canvas.create_line(x0, y0, x0, y1, fill=self.COLOR_SECUNDARIO, width=2)

        visibles = self.filas[: self.paso_actual + 1]
        max_val = max((f["valor"] for f in visibles), default=1)
        if max_val <= 1:
            max_val = 1

        # Líneas guía sin etiquetas repetidas en el eje Y
        guia_valores = sorted({0, round(max_val * 0.5), max_val})
        for gv in guia_valores:
            frac = gv / max_val
            gy = y0 - frac * plot_h * 0.85
            if gv > 0:
                self.canvas.create_line(x0, gy, x1, gy, fill="#cbd5e1", dash=(3, 3))
            self.canvas.create_text(
                x0 - 8, gy, text=str(gv), anchor="e", fill="#475569", font=("Consolas", 9, "bold")
            )

        total_slots = len(self.filas)
        slot_w = plot_w / max(total_slots, 1)
        bar_w = min(slot_w * 0.58, 52)

        for idx, f in enumerate(visibles):
            cx = x0 + (idx + 0.5) * slot_w
            altura = (f["valor"] / max_val) * (plot_h * 0.85)
            by = y0 - altura

            es_actual = idx == self.paso_actual
            color_barra = self.COLOR_ACENTO if es_actual else self.COLOR_SECUNDARIO
            color_borde = self.COLOR_PRIMARIO if es_actual else "#1e3a8a"

            self.canvas.create_rectangle(
                cx - bar_w / 2,
                by,
                cx + bar_w / 2,
                y0,
                fill=color_barra,
                outline=color_borde,
                width=2,
            )
            self.canvas.create_text(
                cx,
                by - 12,
                text=str(f["valor"]),
                fill=self.COLOR_PRIMARIO if es_actual else self.COLOR_TEXTO,
                font=("Consolas", 9, "bold"),
            )
            self.canvas.create_text(
                cx,
                y0 + 13,
                text=f"N{f['pos']}",
                fill=self.COLOR_PRIMARIO if es_actual else self.COLOR_TEXTO,
                font=("Segoe UI", 9, "bold" if es_actual else "normal"),
            )

            poke_key = str(f["pos"])
            dibujo_imagen = False
            if PIL_DISPONIBLE and poke_key in self.poke_images:
                try:
                    orig_img = Image.open(os.path.join(ICON_DIR, f"{poke_key}.png"))
                    orig_img.thumbnail((34, 34), Image.Resampling.LANCZOS)
                    tk_icon = ImageTk.PhotoImage(orig_img)
                    self.canvas_icons.append(tk_icon)
                    self.canvas.create_image(cx, y0 + 38, image=tk_icon, anchor="center")
                    dibujo_imagen = True
                except Exception:
                    dibujo_imagen = False

            if not dibujo_imagen:
                self._dibujar_pokeball_canvas(cx, y0 + 36, r=9 if es_actual else 7)

        self.canvas.create_text(
            x0 + plot_w / 2,
            h - 10,
            text="Evolución de la Muestra por Nivel (i)",
            fill=self.COLOR_SECUNDARIO,
            font=("Segoe UI", 10, "bold"),
        )


if __name__ == "__main__":
    descargar_iconos()
    root = tk.Tk()
    app = AppFibonacciPokemon(root)
    root.mainloop()
