import tkinter as tk
from tkinter import messagebox


class NodoArbol:
    """Representa cada llamada esc(n) dentro del árbol de recursión."""
    def __init__(self, n, nivel):
        self.n = n
        self.nivel = nivel
        self.izq = None
        self.der = None
        self.valor = 0
        self.bx = 0.0  # Coordenada X base (escala 1.0)
        self.by = 0.0  # Coordenada Y base (escala 1.0)
        self.num_llamada = 0


class AppRecursionInfantil:
    def __init__(self, root):
        self.root = root
        self.root.title("Árbol Mágico de Recursión Múltiple - esc(n)")
        self.root.configure(bg="#FFF9E6")

        # Abrir maximizado para aprovechar toda la pantalla (con respaldo seguro)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            self.root.geometry(f"{int(sw * 0.94)}x{int(sh * 0.88)}+20+10")

        self.root.minsize(820, 520)

        # Paleta alegre y amigable para niños
        self.colores_nivel = [
            "#FF595E",  # Rojo sandía
            "#FF924C",  # Naranja mandarina
            "#9B5DE5",  # Morado uva
            "#1982C4",  # Azul cielo
            "#F15BB5",  # Rosa chicle
            "#43AA8B",  # Verde esmeralda
        ]
        self.color_base_2 = "#2EC4B6"   # Verde menta (n == 2)
        self.color_base_1 = "#FFCA3A"   # Amarillo sol (n == 1)

        # Estado del árbol y animación
        self.after_id = None
        self.eventos = []
        self.indice_evento = 0
        self.casos_base_encontrados = []
        self.resultado_final = 0
        self.n_actual = 4
        self.raiz = None
        self.panel_visible = True

        # Geometría base (escala 1.0) y zoom dinámico
        self.espacio_hoja = 98
        self.altura_nivel = 94
        self.margen_y = 70
        self.base_w = 800
        self.base_h = 520
        self.alto_pie_base = 420
        self.zoom = 1.0
        self.offset_x = 0.0
        self.scaled_w = 800
        self.scaled_h = 520

        self._construir_interfaz()

        # Esperar a que la ventana tome su tamaño real antes de dibujar n = 4
        self.root.after(200, lambda: self.iniciar_dibujo(animado=False))

    # ==========================================================
    # INTERFAZ GRÁFICA RESPONSIVA
    # ==========================================================
    def _construir_interfaz(self):
        # 1. Encabezado compacto
        header = tk.Frame(self.root, bg="#4ECDC4", pady=5)
        header.pack(fill="x")

        tk.Label(
            header,
            text="🌳 Árbol Mágico de Recursión Múltiple: esc(n) ✨",
            font=("Comic Sans MS", 15, "bold"),
            bg="#4ECDC4",
            fg="#FFFFFF",
        ).pack()

        # 2. Barra de controles compacta
        controles = tk.Frame(self.root, bg="#FFE66D", pady=6, padx=10)
        controles.pack(fill="x")

        tk.Label(
            controles,
            text="n (1-8):",
            font=("Comic Sans MS", 10, "bold"),
            bg="#FFE66D",
            fg="#2B2D42",
        ).pack(side="left", padx=(0, 4))

        self.var_n = tk.StringVar(value="4")
        self.spin_n = tk.Spinbox(
            controles,
            from_=1,
            to=8,
            width=3,
            textvariable=self.var_n,
            font=("Comic Sans MS", 11, "bold"),
            justify="center",
            bg="#FFFFFF",
            fg="#FF595E",
            relief="solid",
            bd=2,
        )
        self.spin_n.pack(side="left", padx=(0, 8))

        self._crear_boton(
            controles, "🎨 Dibujar", "#FF595E", "#FFFFFF",
            lambda: self.iniciar_dibujo(animado=False)
        ).pack(side="left", padx=3)

        self._crear_boton(
            controles, "✨ Animar", "#9B5DE5", "#FFFFFF",
            lambda: self.iniciar_dibujo(animado=True)
        ).pack(side="left", padx=3)

        # Ejemplos rápidos de la pizarra
        tk.Label(
            controles,
            text=" | Pizarra:",
            font=("Comic Sans MS", 9, "bold"),
            bg="#FFE66D",
            fg="#2B2D42",
        ).pack(side="left", padx=(6, 4))

        self._crear_boton(
            controles, "n=4", "#1982C4", "#FFFFFF",
            lambda: self._cargar_ejemplo(4, animado=True)
        ).pack(side="left", padx=2)

        self._crear_boton(
            controles, "n=6", "#2EC4B6", "#FFFFFF",
            lambda: self._cargar_ejemplo(6, animado=True)
        ).pack(side="left", padx=2)

        # Controles de Zoom
        tk.Label(
            controles,
            text=" | Zoom:",
            font=("Comic Sans MS", 9, "bold"),
            bg="#FFE66D",
            fg="#2B2D42",
        ).pack(side="left", padx=(8, 4))

        self._crear_boton(
            controles, "➖", "#FF924C", "#FFFFFF",
            lambda: self.cambiar_zoom(-0.12)
        ).pack(side="left", padx=2)

        self._crear_boton(
            controles, "🔍 Ajustar", "#43AA8B", "#FFFFFF",
            self.ajustar_vista
        ).pack(side="left", padx=2)

        self._crear_boton(
            controles, "➕", "#FF924C", "#FFFFFF",
            lambda: self.cambiar_zoom(0.12)
        ).pack(side="left", padx=2)

        # Velocidad de animación
        tk.Label(
            controles,
            text=" | Vel:",
            font=("Comic Sans MS", 9, "bold"),
            bg="#FFE66D",
            fg="#2B2D42",
        ).pack(side="left", padx=(8, 2))

        self.velocidad = tk.IntVar(value=400)
        tk.Scale(
            controles,
            from_=100,
            to=850,
            orient="horizontal",
            variable=self.velocidad,
            length=80,
            showvalue=False,
            bg="#FFE66D",
            highlightthickness=0,
            troughcolor="#FFFFFF",
            activebackground="#FF595E",
        ).pack(side="left", padx=(0, 6))

        # Botón para ocultar/mostrar panel lateral
        self.btn_panel = self._crear_boton(
            controles, "📋 Ocultar panel", "#2B2D42", "#FFFFFF",
            self.alternar_panel
        )
        self.btn_panel.pack(side="right", padx=3)

        # 3. Cuerpo principal con divisor ajustable (PanedWindow)
        self.paned = tk.PanedWindow(
            self.root,
            orient="horizontal",
            bg="#FFF9E6",
            sashwidth=7,
            sashrelief="raised",
        )
        self.paned.pack(fill="both", expand=True, padx=8, pady=8)

        # Izquierda: Pizarra gráfica con barras siempre visibles (usando grid)
        marco_pizarra = tk.Frame(self.paned, bg="#E09F3E", bd=5, relief="ridge")
        marco_pizarra.grid_rowconfigure(0, weight=1)
        marco_pizarra.grid_columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            marco_pizarra,
            bg="#FFFFFF",
            highlightthickness=0,
            cursor="hand2",
        )
        scroll_y = tk.Scrollbar(marco_pizarra, orient="vertical", command=self.canvas.yview)
        scroll_x = tk.Scrollbar(marco_pizarra, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=scroll_x.set, yscrollcommand=scroll_y.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        # Arrastrar pizarra con el mouse y hacer zoom con Ctrl + Rueda
        self.canvas.bind("<ButtonPress-1>", self._iniciar_arrastre)
        self.canvas.bind("<B1-Motion>", self._arrastrar)
        self.canvas.bind("<Control-MouseWheel>", self._zoom_rueda)

        self.paned.add(marco_pizarra, stretch="always", minsize=450)

        # Derecha: Panel informativo compacto
        self.panel_der = tk.Frame(self.paned, bg="#FFF9E6")
        self.paned.add(self.panel_der, stretch="never", minsize=250, width=295)

        # Tarjeta 1: Resultado grande
        card_res = tk.Frame(self.panel_der, bg="#FF6B6B", bd=2, relief="ridge", padx=8, pady=6)
        card_res.pack(fill="x", pady=(0, 7))

        self.lbl_resultado = tk.Label(
            card_res,
            text="Resultado: —",
            font=("Comic Sans MS", 13, "bold"),
            bg="#FF6B6B",
            fg="#FFFFFF",
        )
        self.lbl_resultado.pack()

        self.lbl_suma = tk.Label(
            card_res,
            text="Casos base: esperando...",
            font=("Comic Sans MS", 8, "bold"),
            bg="#FF6B6B",
            fg="#FFF9E6",
            wraplength=265,
        )
        self.lbl_suma.pack()

        # Tarjeta 2: Pseudocódigo de la pizarra
        card_pseudo = tk.Frame(self.panel_der, bg="#E8F8F5", bd=2, relief="solid", padx=8, pady=5)
        card_pseudo.pack(fill="x", pady=(0, 7))

        tk.Label(
            card_pseudo,
            text="📘 Receta de la Pizarra",
            font=("Comic Sans MS", 9, "bold"),
            bg="#E8F8F5",
            fg="#1982C4",
        ).pack(anchor="w")

        pseudocodigo = (
            "function esc(n)\n"
            "  if n == 1  return 1\n"
            "  if n == 2  return 2\n"
            "  return esc(n-1) + esc(n-2)\n"
            "fin esc"
        )
        tk.Label(
            card_pseudo,
            text=pseudocodigo,
            font=("Consolas", 9, "bold"),
            bg="#FFFFFF",
            fg="#2B2D42",
            justify="left",
            padx=6,
            pady=4,
        ).pack(fill="x", pady=(3, 0))

        # Tarjeta 3: Leyenda compacta
        card_leyenda = tk.Frame(self.panel_der, bg="#FFF0F6", bd=2, relief="solid", padx=8, pady=5)
        card_leyenda.pack(fill="x", pady=(0, 7))

        tk.Label(
            card_leyenda,
            text="🎨 Colores",
            font=("Comic Sans MS", 9, "bold"),
            bg="#FFF0F6",
            fg="#9B5DE5",
        ).pack(anchor="w")

        leyendas = [
            ("#FF595E", "Burbujas: se dividen en 2"),
            (self.color_base_2, "Verde: caso base esc(2) -> 2"),
            (self.color_base_1, "Amarillo: caso base esc(1) -> 1"),
        ]
        for color, texto in leyendas:
            fila = tk.Frame(card_leyenda, bg="#FFF0F6")
            fila.pack(fill="x", pady=1)
            tk.Label(fila, bg=color, width=2, relief="solid", bd=1).pack(side="left", padx=(0, 6))
            tk.Label(
                fila, text=texto, font=("Comic Sans MS", 8),
                bg="#FFF0F6", fg="#2B2D42"
            ).pack(side="left")

        # Tarjeta 4: Prueba de escritorio paso a paso
        card_traza = tk.Frame(self.panel_der, bg="#FFFFFF", bd=2, relief="solid", padx=6, pady=5)
        card_traza.pack(fill="both", expand=True)

        tk.Label(
            card_traza,
            text="📝 Prueba de Escritorio",
            font=("Comic Sans MS", 9, "bold"),
            bg="#FFFFFF",
            fg="#FF595E",
        ).pack(anchor="w", pady=(0, 3))

        frame_txt = tk.Frame(card_traza, bg="#FFFFFF")
        frame_txt.pack(fill="both", expand=True)

        scroll_traza = tk.Scrollbar(frame_txt)
        scroll_traza.pack(side="right", fill="y")

        self.txt_traza = tk.Text(
            frame_txt,
            font=("Consolas", 8),
            bg="#FFFEF7",
            fg="#2B2D42",
            yscrollcommand=scroll_traza.set,
            relief="flat",
            wrap="word",
        )
        self.txt_traza.pack(side="left", fill="both", expand=True)
        scroll_traza.config(command=self.txt_traza.yview)

        self.txt_traza.tag_config("llamada", foreground="#1982C4", font=("Consolas", 8, "bold"))
        self.txt_traza.tag_config("base", foreground="#1B998B", font=("Consolas", 8, "bold"))
        self.txt_traza.tag_config("retorno", foreground="#9B5DE5", font=("Consolas", 8, "bold"))

    def _crear_boton(self, padre, texto, bg, fg, comando):
        return tk.Button(
            padre,
            text=texto,
            font=("Comic Sans MS", 9, "bold"),
            bg=bg,
            fg=fg,
            activebackground="#2B2D42",
            activeforeground="#FFFFFF",
            relief="raised",
            bd=2,
            padx=7,
            pady=2,
            cursor="hand2",
            command=comando,
        )

    def _cargar_ejemplo(self, valor, animado=True):
        self.var_n.set(str(valor))
        self.iniciar_dibujo(animado=animado)

    def alternar_panel(self):
        if self.panel_visible:
            self.paned.forget(self.panel_der)
            self.btn_panel.config(text="📋 Mostrar panel")
            self.panel_visible = False
        else:
            self.paned.add(self.panel_der, stretch="never", minsize=250, width=295)
            self.btn_panel.config(text="📋 Ocultar panel")
            self.panel_visible = True
        self.root.after(60, self.ajustar_vista)

    # ==========================================================
    # NAVEGACIÓN (ARRASTRAR Y ZOOM)
    # ==========================================================
    def _iniciar_arrastre(self, event):
        self.canvas.scan_mark(event.x, event.y)

    def _arrastrar(self, event):
        self.canvas.scan_dragto(event.x, event.y, gain=1)

    def _zoom_rueda(self, event):
        delta = 0.12 if event.delta > 0 else -0.12
        self.cambiar_zoom(delta)

    def cambiar_zoom(self, delta):
        if self.raiz is None:
            return
        self.zoom = max(0.35, min(1.8, self.zoom + delta))
        self._redibujar_canvas_actual()

    def ajustar_vista(self):
        if self.raiz is None:
            return
        self.zoom = self._calcular_zoom_auto()
        self._redibujar_canvas_actual()

    def _calcular_zoom_auto(self):
        self.root.update_idletasks()
        cw = max(self.canvas.winfo_width(), 450)
        ch = max(self.canvas.winfo_height(), 350)
        zx = (cw - 20) / self.base_w
        zy = (ch - 20) / self.base_h
        # Ajusta para que quepa todo sin verse exageradamente grande ni diminuto
        return max(0.45, min(1.08, zx, zy))

    # ==========================================================
    # ALGORITMO DE RECURSIÓN MÚLTIPLE
    # ==========================================================
    def _construir_arbol_y_eventos(self, n, nivel, contador, hoja_idx, padre=None):
        nodo = NodoArbol(n, nivel)
        contador[0] += 1
        nodo.num_llamada = contador[0]
        nodo.by = self.margen_y + nivel * self.altura_nivel

        self.eventos.append(("entrar", nodo, padre))

        # Casos base
        if n == 1 or n == 2:
            nodo.valor = n
            nodo.bx = hoja_idx[0] * self.espacio_hoja
            hoja_idx[0] += 1
            self.eventos.append(("base", nodo, padre))
            return nodo

        # Recursión múltiple: esc(n - 1) + esc(n - 2)
        nodo.izq = self._construir_arbol_y_eventos(n - 1, nivel + 1, contador, hoja_idx, nodo)
        nodo.der = self._construir_arbol_y_eventos(n - 2, nivel + 1, contador, hoja_idx, nodo)
        nodo.valor = nodo.izq.valor + nodo.der.valor
        nodo.bx = (nodo.izq.bx + nodo.der.bx) / 2.0

        self.eventos.append(("retornar", nodo, padre))
        return nodo

    def _altura_arbol(self, nodo):
        if nodo is None:
            return 0
        return 1 + max(self._altura_arbol(nodo.izq), self._altura_arbol(nodo.der))

    def _desplazar_bx(self, nodo, dx):
        if nodo is None:
            return
        nodo.bx += dx
        self._desplazar_bx(nodo.izq, dx)
        self._desplazar_bx(nodo.der, dx)

    # ==========================================================
    # CONTROL DE EJECUCIÓN Y ANIMACIÓN
    # ==========================================================
    def iniciar_dibujo(self, animado=False):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        try:
            n = int(self.var_n.get())
            if n < 1 or n > 8:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Valor fuera de rango",
                "Ingresa un número entero entre 1 y 8.",
            )
            return

        self.n_actual = n
        self.txt_traza.delete("1.0", tk.END)
        self.eventos = []
        self.indice_evento = 0
        self.casos_base_encontrados = []
        self.lbl_resultado.config(text="Calculando...")
        self.lbl_suma.config(text="Observa cómo crece el árbol...")

        contador = [0]
        hoja_idx = [0]
        self.raiz = self._construir_arbol_y_eventos(n, 0, contador, hoja_idx)
        self.resultado_final = self.raiz.valor

        # Calcular área base exacta del árbol y centrarlo
        num_hojas = hoja_idx[0]
        altura = self._altura_arbol(self.raiz)
        ancho_hojas = (num_hojas - 1) * self.espacio_hoja
        self.base_w = max(560, ancho_hojas + 190)
        self.alto_pie_base = self.margen_y + (altura - 1) * self.altura_nivel + 115
        self.base_h = self.alto_pie_base + 55

        dx = (self.base_w - ancho_hojas) / 2.0
        self._desplazar_bx(self.raiz, dx)

        # Auto-zoom para que quepa completo en pantalla
        self.zoom = self._calcular_zoom_auto()

        if animado:
            self._preparar_fondo_canvas()
            self._siguiente_paso()
        else:
            for ev in self.eventos:
                self._registrar_evento_traza(ev)
            self.indice_evento = len(self.eventos)
            self._redibujar_canvas_actual()
            self._actualizar_panel_resultado()

    def _siguiente_paso(self):
        if self.indice_evento < len(self.eventos):
            ev = self.eventos[self.indice_evento]
            self._dibujar_evento_canvas(ev)
            self._registrar_evento_traza(ev)
            self.indice_evento += 1
            self.after_id = self.root.after(self.velocidad.get(), self._siguiente_paso)
        else:
            self.after_id = None
            self._dibujar_banner_resultado()
            self._actualizar_panel_resultado()

    def _registrar_evento_traza(self, evento):
        tipo, nodo, _ = evento
        sangria = "  " * nodo.nivel
        if tipo == "entrar":
            self.txt_traza.insert(
                tk.END, f"{sangria}#{nodo.num_llamada} Entra a esc({nodo.n})\n", "llamada"
            )
        elif tipo == "base":
            self.casos_base_encontrados.append(nodo.valor)
            self.txt_traza.insert(
                tk.END, f"{sangria}  ★ Caso base -> retorna {nodo.valor}\n", "base"
            )
        elif tipo == "retornar":
            self.txt_traza.insert(
                tk.END,
                f"{sangria}  ✔ esc({nodo.n})={nodo.izq.valor}+{nodo.der.valor}={nodo.valor}\n",
                "retorno",
            )
        self.txt_traza.see(tk.END)

    def _actualizar_panel_resultado(self):
        suma_str = " + ".join(str(v) for v in self.casos_base_encontrados)
        self.lbl_resultado.config(text=f"🎉 Resultado: {self.resultado_final}")
        self.lbl_suma.config(text=f"Casos base: {suma_str} = {self.resultado_final}")

    # ==========================================================
    # DIBUJO ESCALADO EN EL CANVAS
    # ==========================================================
    def _coord(self, bx, by):
        return self.offset_x + bx * self.zoom, by * self.zoom

    def _preparar_fondo_canvas(self):
        self.canvas.delete("all")
        self.root.update_idletasks()
        cw = max(self.canvas.winfo_width(), 450)
        ch = max(self.canvas.winfo_height(), 350)

        self.scaled_w = max(cw, int(self.base_w * self.zoom))
        self.scaled_h = max(ch, int(self.base_h * self.zoom))
        self.offset_x = (self.scaled_w - self.base_w * self.zoom) / 2.0

        self.canvas.configure(scrollregion=(0, 0, self.scaled_w, self.scaled_h))

        # Cuadrícula suave
        paso = max(24, int(40 * self.zoom))
        for x in range(0, self.scaled_w + paso, paso):
            self.canvas.create_line(x, 0, x, self.scaled_h, fill="#F1F6FA", width=1)
        for y in range(0, self.scaled_h + paso, paso):
            self.canvas.create_line(0, y, self.scaled_w, y, fill="#F1F6FA", width=1)

        # Cartel "Cuando n = ..." en la esquina superior izquierda
        z = self.zoom
        self._crear_rect_redondeado(
            12, 10, 12 + 165 * max(0.75, z), 10 + 34 * max(0.75, z),
            r=12, fill="#FFF3B0", outline="#FFB703", width=2
        )
        self.canvas.create_text(
            12 + 82 * max(0.75, z), 10 + 17 * max(0.75, z),
            text=f"Cuando n = {self.n_actual}",
            font=("Comic Sans MS", max(9, int(12 * z)), "bold"),
            fill="#E07A5F",
        )

        # Tip discreto de navegación
        self.canvas.create_text(
            self.scaled_w - 14, 18,
            anchor="e",
            text=f"Zoom: {int(self.zoom * 100)}% (arrastra para mover)",
            font=("Comic Sans MS", 8),
            fill="#8D99AE",
        )

    def _redibujar_canvas_actual(self):
        self._preparar_fondo_canvas()
        for i in range(self.indice_evento):
            self._dibujar_evento_canvas(self.eventos[i])
        if self.indice_evento >= len(self.eventos) and len(self.eventos) > 0:
            self._dibujar_banner_resultado()

    def _dibujar_evento_canvas(self, evento):
        tipo, nodo, padre = evento
        z = self.zoom
        nx, ny = self._coord(nodo.bx, nodo.by)
        ry_nodo = 21 * z

        if tipo == "entrar":
            if padre is not None:
                px, py = self._coord(padre.bx, padre.by)
                es_izq = (padre.izq is nodo)
                color_rama = "#FF758F" if es_izq else "#4CC9F0"
                self.canvas.create_line(
                    px, py + ry_nodo,
                    nx, ny - ry_nodo,
                    fill=color_rama,
                    width=max(2, 3.2 * z),
                    capstyle="round",
                )
                mx = (px + nx) / 2.0
                my = (py + ny) / 2.0
                self.canvas.create_text(
                    mx + (-13 * z if es_izq else 13 * z),
                    my - 2 * z,
                    text="n-1" if es_izq else "n-2",
                    font=("Comic Sans MS", max(6, int(8 * z)), "bold"),
                    fill=color_rama,
                )

            self._dibujar_nodo(nodo, nx, ny)

        elif tipo == "base":
            y_fin = ny + 50 * z
            r_medalla = 15 * z
            color_tallo = "#2EC4B6" if nodo.n == 2 else "#FFB703"

            self.canvas.create_line(
                nx, ny + ry_nodo,
                nx, y_fin - r_medalla,
                fill=color_tallo,
                width=max(2, 3.2 * z),
                capstyle="round",
            )
            self.canvas.create_oval(
                nx - r_medalla, y_fin - r_medalla,
                nx + r_medalla, y_fin + r_medalla,
                fill=color_tallo,
                outline="#FFFFFF",
                width=max(1, int(2 * z)),
            )
            color_num = "#FFFFFF" if nodo.n == 2 else "#2B2D42"
            self.canvas.create_text(
                nx, y_fin,
                text=str(nodo.valor),
                font=("Comic Sans MS", max(7, int(11 * z)), "bold"),
                fill=color_num,
            )
            self.canvas.create_text(
                nx, y_fin + 22 * z,
                text="base",
                font=("Comic Sans MS", max(6, int(8 * z)), "bold"),
                fill="#6C757D",
            )

        elif tipo == "retornar":
            bx = nx + 34 * z
            by = ny - 18 * z
            bw = 18 * z
            bh = 10 * z
            self._crear_rect_redondeado(
                bx - bw, by - bh, bx + bw, by + bh,
                r=max(4, 9 * z), fill="#06D6A0", outline="#FFFFFF", width=max(1, int(2 * z))
            )
            self.canvas.create_text(
                bx, by,
                text=f"={nodo.valor}",
                font=("Comic Sans MS", max(6, int(9 * z)), "bold"),
                fill="#FFFFFF",
            )

    def _dibujar_nodo(self, nodo, nx, ny):
        z = self.zoom
        rx, ry = 35 * z, 21 * z
        if nodo.n == 2:
            color = self.color_base_2
            texto_color = "#FFFFFF"
        elif nodo.n == 1:
            color = self.color_base_1
            texto_color = "#2B2D42"
        else:
            color = self.colores_nivel[nodo.nivel % len(self.colores_nivel)]
            texto_color = "#FFFFFF"

        # Sombra suave
        self._crear_rect_redondeado(
            nx - rx + 3 * z, ny - ry + 4 * z,
            nx + rx + 3 * z, ny + ry + 4 * z,
            r=max(5, 18 * z), fill="#DDE5EC", outline=""
        )

        # Burbuja principal
        self._crear_rect_redondeado(
            nx - rx, ny - ry,
            nx + rx, ny + ry,
            r=max(5, 18 * z), fill=color, outline="#FFFFFF", width=max(1, int(2.5 * z))
        )

        self.canvas.create_text(
            nx, ny,
            text=f"esc({nodo.n})",
            font=("Comic Sans MS", max(7, int(11 * z)), "bold"),
            fill=texto_color,
        )

    def _dibujar_banner_resultado(self):
        z = self.zoom
        cx = self.scaled_w / 2.0
        cy = self.alto_pie_base * z + 10 * z
        bw = 140 * max(0.7, z)
        bh = 22 * max(0.7, z)

        self._crear_rect_redondeado(
            cx - bw, cy - bh, cx + bw, cy + bh,
            r=max(8, 18 * z), fill="#FFE66D", outline="#FF595E", width=3
        )
        self.canvas.create_text(
            cx, cy,
            text=f"⭐ Resultado: {self.resultado_final} ⭐",
            font=("Comic Sans MS", max(10, int(14 * z)), "bold"),
            fill="#FF595E",
        )

    def _crear_rect_redondeado(self, x1, y1, x2, y2, r=15, **kwargs):
        r = max(3, min(r, (x2 - x1) / 2.0, (y2 - y1) / 2.0))
        puntos = [
            x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
            x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
            x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
            x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,
        ]
        return self.canvas.create_polygon(puntos, smooth=True, **kwargs)


if __name__ == "__main__":
    ventana = tk.Tk()
    app = AppRecursionInfantil(ventana)
    ventana.mainloop()
