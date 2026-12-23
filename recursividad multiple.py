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
        self.x = 0
        self.y = 0
        self.num_llamada = 0


class AppRecursionInfantil:
    def __init__(self, root):
        self.root = root
        self.root.title("Árbol Mágico de Recursión Múltiple - esc(n)")
        self.root.geometry("1180x720")
        self.root.configure(bg="#FFF9E6")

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

        # Control de animación
        self.after_id = None
        self.eventos = []
        self.indice_evento = 0
        self.casos_base_encontrados = []
        self.resultado_final = 0
        self.n_actual = 4

        # Parámetros de dibujo del árbol
        self.espacio_hoja = 96
        self.altura_nivel = 96
        self.margen_x = 70
        self.margen_y = 65

        self._construir_interfaz()

        # Dibuja automáticamente el primer ejemplo de la pizarra (n = 4)
        self.root.after(200, lambda: self.iniciar_dibujo(animado=False))

    # ==========================================================
    # INTERFAZ GRÁFICA
    # ==========================================================
    def _construir_interfaz(self):
        # 1. Encabezado colorido
        header = tk.Frame(self.root, bg="#4ECDC4", pady=10)
        header.pack(fill="x")

        tk.Label(
            header,
            text="🌳 Árbol Mágico de Recursión Múltiple: esc(n) ✨",
            font=("Comic Sans MS", 20, "bold"),
            bg="#4ECDC4",
            fg="#FFFFFF",
        ).pack()

        tk.Label(
            header,
            text="¡Mira cómo cada número se divide en dos ramitas hasta llegar a los casos base!",
            font=("Comic Sans MS", 10, "bold"),
            bg="#4ECDC4",
            fg="#FFF9E6",
        ).pack()

        # 2. Barra de controles
        controles = tk.Frame(self.root, bg="#FFE66D", pady=10, padx=15)
        controles.pack(fill="x")

        tk.Label(
            controles,
            text="Elige n (1 a 8):",
            font=("Comic Sans MS", 12, "bold"),
            bg="#FFE66D",
            fg="#2B2D42",
        ).pack(side="left", padx=(0, 8))

        self.var_n = tk.StringVar(value="4")
        self.spin_n = tk.Spinbox(
            controles,
            from_=1,
            to=8,
            width=4,
            textvariable=self.var_n,
            font=("Comic Sans MS", 13, "bold"),
            justify="center",
            bg="#FFFFFF",
            fg="#FF595E",
            relief="solid",
            bd=2,
        )
        self.spin_n.pack(side="left", padx=(0, 12))

        self._crear_boton(
            controles, "🎨 Dibujar Árbol", "#FF595E", "#FFFFFF",
            lambda: self.iniciar_dibujo(animado=False)
        ).pack(side="left", padx=5)

        self._crear_boton(
            controles, "✨ Animar Paso a Paso", "#9B5DE5", "#FFFFFF",
            lambda: self.iniciar_dibujo(animado=True)
        ).pack(side="left", padx=5)

        # Atajos rápidos para los ejemplos de la pizarra
        tk.Label(
            controles,
            text="  |  Ejemplos pizarra:",
            font=("Comic Sans MS", 11, "bold"),
            bg="#FFE66D",
            fg="#2B2D42",
        ).pack(side="left", padx=(10, 6))

        self._crear_boton(
            controles, "n = 4", "#1982C4", "#FFFFFF",
            lambda: self._cargar_ejemplo(4, animado=True)
        ).pack(side="left", padx=4)

        self._crear_boton(
            controles, "n = 6", "#2EC4B6", "#FFFFFF",
            lambda: self._cargar_ejemplo(6, animado=True)
        ).pack(side="left", padx=4)

        # Control de velocidad para la animación
        tk.Label(
            controles,
            text="  Velocidad:",
            font=("Comic Sans MS", 10, "bold"),
            bg="#FFE66D",
            fg="#2B2D42",
        ).pack(side="left", padx=(14, 4))

        self.velocidad = tk.IntVar(value=450)
        tk.Scale(
            controles,
            from_=120,
            to=900,
            orient="horizontal",
            variable=self.velocidad,
            length=110,
            showvalue=False,
            bg="#FFE66D",
            highlightthickness=0,
            troughcolor="#FFFFFF",
            activebackground="#FF595E",
        ).pack(side="left")

        # 3. Cuerpo principal (Izquierda: Pizarra gráfica | Derecha: Info y Prueba de escritorio)
        cuerpo = tk.Frame(self.root, bg="#FFF9E6", padx=12, pady=12)
        cuerpo.pack(fill="both", expand=True)

        # Marco estilo pizarra con borde de madera amigable
        marco_pizarra = tk.Frame(cuerpo, bg="#E09F3E", bd=6, relief="ridge")
        marco_pizarra.pack(side="left", fill="both", expand=True, padx=(0, 12))

        self.canvas = tk.Canvas(
            marco_pizarra,
            bg="#FFFFFF",
            highlightthickness=0,
        )
        scroll_x = tk.Scrollbar(marco_pizarra, orient="horizontal", command=self.canvas.xview)
        scroll_y = tk.Scrollbar(marco_pizarra, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=scroll_x.set, yscrollcommand=scroll_y.set)

        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Panel lateral derecho
        panel_der = tk.Frame(cuerpo, bg="#FFF9E6", width=330)
        panel_der.pack(side="right", fill="y")
        panel_der.pack_propagate(False)

        # Tarjeta 1: Resultado grande
        card_res = tk.Frame(panel_der, bg="#FF6B6B", bd=3, relief="ridge", padx=10, pady=8)
        card_res.pack(fill="x", pady=(0, 10))

        self.lbl_resultado = tk.Label(
            card_res,
            text="Resultado: —",
            font=("Comic Sans MS", 16, "bold"),
            bg="#FF6B6B",
            fg="#FFFFFF",
        )
        self.lbl_resultado.pack()

        self.lbl_suma = tk.Label(
            card_res,
            text="Casos base: esperando...",
            font=("Comic Sans MS", 9, "bold"),
            bg="#FF6B6B",
            fg="#FFF9E6",
            wraplength=300,
        )
        self.lbl_suma.pack()

        # Tarjeta 2: Pseudocódigo igual al de la pizarra
        card_pseudo = tk.Frame(panel_der, bg="#E8F8F5", bd=2, relief="solid", padx=10, pady=8)
        card_pseudo.pack(fill="x", pady=(0, 10))

        tk.Label(
            card_pseudo,
            text="📘 Receta de la Pizarra",
            font=("Comic Sans MS", 11, "bold"),
            bg="#E8F8F5",
            fg="#1982C4",
        ).pack(anchor="w")

        pseudocodigo = (
            "function esc(n)\n"
            "  if n == 1  return 1   (Caso base)\n"
            "  if n == 2  return 2   (Caso base)\n"
            "  return esc(n-1) + esc(n-2)\n"
            "fin esc"
        )
        tk.Label(
            card_pseudo,
            text=pseudocodigo,
            font=("Consolas", 10, "bold"),
            bg="#FFFFFF",
            fg="#2B2D42",
            justify="left",
            padx=8,
            pady=6,
            relief="flat",
        ).pack(fill="x", pady=(4, 0))

        # Tarjeta 3: Leyenda de colores
        card_leyenda = tk.Frame(panel_der, bg="#FFF0F6", bd=2, relief="solid", padx=10, pady=6)
        card_leyenda.pack(fill="x", pady=(0, 10))

        tk.Label(
            card_leyenda,
            text="🎨 Significado de Colores",
            font=("Comic Sans MS", 10, "bold"),
            bg="#FFF0F6",
            fg="#9B5DE5",
        ).pack(anchor="w")

        leyendas = [
            ("#FF595E", "Burbujas de colores: Se siguen dividiendo"),
            (self.color_base_2, "Verde menta: Caso base esc(2) -> 2"),
            (self.color_base_1, "Amarillo sol: Caso base esc(1) -> 1"),
        ]
        for color, texto in leyendas:
            fila = tk.Frame(card_leyenda, bg="#FFF0F6")
            fila.pack(fill="x", pady=2)
            tk.Label(fila, bg=color, width=2, height=1, relief="solid", bd=1).pack(side="left", padx=(0, 6))
            tk.Label(
                fila, text=texto, font=("Comic Sans MS", 9),
                bg="#FFF0F6", fg="#2B2D42"
            ).pack(side="left")

        # Tarjeta 4: Prueba de escritorio paso a paso
        card_traza = tk.Frame(panel_der, bg="#FFFFFF", bd=2, relief="solid", padx=8, pady=6)
        card_traza.pack(fill="both", expand=True)

        tk.Label(
            card_traza,
            text="📝 Prueba de Escritorio (Paso a paso)",
            font=("Comic Sans MS", 10, "bold"),
            bg="#FFFFFF",
            fg="#FF595E",
        ).pack(anchor="w", pady=(0, 4))

        frame_txt = tk.Frame(card_traza, bg="#FFFFFF")
        frame_txt.pack(fill="both", expand=True)

        scroll_traza = tk.Scrollbar(frame_txt)
        scroll_traza.pack(side="right", fill="y")

        self.txt_traza = tk.Text(
            frame_txt,
            font=("Consolas", 9),
            bg="#FFFEF7",
            fg="#2B2D42",
            yscrollcommand=scroll_traza.set,
            relief="flat",
            wrap="word",
        )
        self.txt_traza.pack(side="left", fill="both", expand=True)
        scroll_traza.config(command=self.txt_traza.yview)

        # Colores para el texto de la prueba de escritorio
        self.txt_traza.tag_config("llamada", foreground="#1982C4", font=("Consolas", 9, "bold"))
        self.txt_traza.tag_config("base", foreground="#1B998B", font=("Consolas", 9, "bold"))
        self.txt_traza.tag_config("retorno", foreground="#9B5DE5", font=("Consolas", 9, "bold"))

    def _crear_boton(self, padre, texto, bg, fg, comando):
        return tk.Button(
            padre,
            text=texto,
            font=("Comic Sans MS", 10, "bold"),
            bg=bg,
            fg=fg,
            activebackground="#2B2D42",
            activeforeground="#FFFFFF",
            relief="raised",
            bd=2,
            padx=10,
            pady=4,
            cursor="hand2",
            command=comando,
        )

    def _cargar_ejemplo(self, valor, animado=True):
        self.var_n.set(str(valor))
        self.iniciar_dibujo(animado=animado)

    # ==========================================================
    # ALGORITMO DE RECURSIÓN MÚLTIPLE + POSICIONAMIENTO
    # ==========================================================
    def _construir_arbol_y_eventos(self, n, nivel, contador, hoja_idx, padre=None):
        """
        Ejecuta la recursión múltiple esc(n), calcula coordenadas (x, y)
        para que ningún nodo se encime y registra los pasos de la traza.
        """
        nodo = NodoArbol(n, nivel)
        contador[0] += 1
        nodo.num_llamada = contador[0]
        nodo.y = self.margen_y + nivel * self.altura_nivel

        # Evento 1: entrar a la función
        self.eventos.append(("entrar", nodo, padre))

        # Casos base (exactos a la pizarra)
        if n == 1 or n == 2:
            nodo.valor = n
            nodo.x = self.margen_x + hoja_idx[0] * self.espacio_hoja
            hoja_idx[0] += 1
            self.eventos.append(("base", nodo, padre))
            return nodo

        # Recursión múltiple: esc(n - 1) + esc(n - 2)
        nodo.izq = self._construir_arbol_y_eventos(n - 1, nivel + 1, contador, hoja_idx, nodo)
        nodo.der = self._construir_arbol_y_eventos(n - 2, nivel + 1, contador, hoja_idx, nodo)
        nodo.valor = nodo.izq.valor + nodo.der.valor

        # Centrar el nodo padre entre sus dos hijos
        nodo.x = (nodo.izq.x + nodo.der.x) / 2

        # Evento 3: sumar resultados al regresar
        self.eventos.append(("retornar", nodo, padre))
        return nodo

    def _altura_arbol(self, nodo):
        if nodo is None:
            return 0
        return 1 + max(self._altura_arbol(nodo.izq), self._altura_arbol(nodo.der))

    # ==========================================================
    # CONTROL DE DIBUJO Y ANIMACIÓN
    # ==========================================================
    def iniciar_dibujo(self, animado=False):
        # Cancelar animación previa si existiera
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
                "Por favor ingresa un número entero entre 1 y 8 para que el árbol se vea súper bonito.",
            )
            return

        self.n_actual = n
        self.canvas.delete("all")
        self.txt_traza.delete("1.0", tk.END)
        self.eventos = []
        self.indice_evento = 0
        self.casos_base_encontrados = []
        self.lbl_resultado.config(text="Calculando...")
        self.lbl_suma.config(text="Observa cómo crece el árbol...")

        # Construir árbol y calcular posiciones
        contador = [0]
        hoja_idx = [0]
        raiz = self._construir_arbol_y_eventos(n, 0, contador, hoja_idx)
        self.resultado_final = raiz.valor

        # Ajustar el tamaño del lienzo (pizarra)
        num_hojas = hoja_idx[0]
        altura = self._altura_arbol(raiz)
        ancho_total = max(780, self.margen_x * 2 + (num_hojas - 1) * self.espacio_hoja + 120)
        alto_total = max(560, self.margen_y + altura * self.altura_nivel + 150)

        # Si el árbol es más angosto que la pizarra, lo centramos horizontalmente
        ancho_arbol = (num_hojas - 1) * self.espacio_hoja
        desplazamiento_x = (ancho_total - ancho_arbol) / 2 - self.margen_x
        self._desplazar_x(raiz, desplazamiento_x)

        self.canvas.configure(scrollregion=(0, 0, ancho_total, alto_total))
        self._dibujar_fondo_pizarra(ancho_total, alto_total, n)

        self.ancho_actual = ancho_total
        self.alto_pie = self.margen_y + (altura - 1) * self.altura_nivel + 110

        if animado:
            self._siguiente_paso()
        else:
            for ev in self.eventos:
                self._procesar_evento(ev)
            self._finalizar_dibujo()

    def _desplazar_x(self, nodo, dx):
        if nodo is None:
            return
        nodo.x += dx
        self._desplazar_x(nodo.izq, dx)
        self._desplazar_x(nodo.der, dx)

    def _siguiente_paso(self):
        if self.indice_evento < len(self.eventos):
            self._procesar_evento(self.eventos[self.indice_evento])
            self.indice_evento += 1
            self.after_id = self.root.after(self.velocidad.get(), self._siguiente_paso)
        else:
            self.after_id = None
            self._finalizar_dibujo()

    # ==========================================================
    # ELEMENTOS GRÁFICOS EN EL CANVAS
    # ==========================================================
    def _dibujar_fondo_pizarra(self, ancho, alto, n):
        # Cuadrícula suave tipo cuaderno infantil
        for x in range(0, int(ancho), 40):
            self.canvas.create_line(x, 0, x, alto, fill="#F1F6FA", width=1)
        for y in range(0, int(alto), 40):
            self.canvas.create_line(0, y, ancho, y, fill="#F1F6FA", width=1)

        # Título en la esquina superior izquierda (como en la pizarra)
        self._crear_rect_redondeado(18, 14, 230, 52, r=14, fill="#FFF3B0", outline="#FFB703", width=2)
        self.canvas.create_text(
            124, 33,
            text=f"Cuando  n = {n}",
            font=("Comic Sans MS", 13, "bold"),
            fill="#E07A5F",
        )

    def _procesar_evento(self, evento):
        tipo, nodo, padre = evento
        sangria = "  " * nodo.nivel

        if tipo == "entrar":
            # Dibujar rama desde el padre
            if padre is not None:
                es_izquierda = (padre.izq is nodo)
                color_rama = "#FF758F" if es_izquierda else "#4CC9F0"
                self.canvas.create_line(
                    padre.x, padre.y + 22,
                    nodo.x, nodo.y - 22,
                    fill=color_rama,
                    width=3.5,
                    capstyle="round",
                )
                # Etiqueta pequeña (-1 o -2) en la rama
                mx = (padre.x + nodo.x) / 2
                my = (padre.y + nodo.y) / 2
                etiqueta_rama = "n-1" if es_izquierda else "n-2"
                self.canvas.create_text(
                    mx + (-14 if es_izquierda else 14),
                    my - 2,
                    text=etiqueta_rama,
                    font=("Comic Sans MS", 8, "bold"),
                    fill=color_rama,
                )

            # Dibujar burbuja del nodo esc(n)
            self._dibujar_nodo(nodo)

            # Registrar en prueba de escritorio
            self.txt_traza.insert(
                tk.END,
                f"{sangria}#{nodo.num_llamada} Entra a esc({nodo.n})\n",
                "llamada",
            )
            self.txt_traza.see(tk.END)

        elif tipo == "base":
            # Línea vertical hacia el valor del caso base (igual a la pizarra)
            y_fin = nodo.y + 52
            color_tallo = "#2EC4B6" if nodo.n == 2 else "#FFB703"
            self.canvas.create_line(
                nodo.x, nodo.y + 22,
                nodo.x, y_fin - 15,
                fill=color_tallo,
                width=3.5,
                capstyle="round",
            )
            # Medalla con el número devuelto (1 o 2)
            self.canvas.create_oval(
                nodo.x - 16, y_fin - 16,
                nodo.x + 16, y_fin + 16,
                fill=color_tallo,
                outline="#FFFFFF",
                width=2,
            )
            color_num = "#FFFFFF" if nodo.n == 2 else "#2B2D42"
            self.canvas.create_text(
                nodo.x, y_fin,
                text=str(nodo.valor),
                font=("Comic Sans MS", 12, "bold"),
                fill=color_num,
            )
            self.canvas.create_text(
                nodo.x, y_fin + 24,
                text="base",
                font=("Comic Sans MS", 8, "bold"),
                fill="#6C757D",
            )

            self.casos_base_encontrados.append(nodo.valor)
            self.txt_traza.insert(
                tk.END,
                f"{sangria}  ★ Caso base -> retorna {nodo.valor}\n",
                "base",
            )
            self.txt_traza.see(tk.END)

        elif tipo == "retornar":
            # Globito verde al lado del nodo con la suma obtenida
            rx = nodo.x + 36
            ry = nodo.y - 18
            self._crear_rect_redondeado(
                rx - 18, ry - 11, rx + 20, ry + 11,
                r=10, fill="#06D6A0", outline="#FFFFFF", width=2
            )
            self.canvas.create_text(
                rx + 1, ry,
                text=f"={nodo.valor}",
                font=("Comic Sans MS", 9, "bold"),
                fill="#FFFFFF",
            )

            self.txt_traza.insert(
                tk.END,
                f"{sangria}  ✔ esc({nodo.n}) = {nodo.izq.valor} + {nodo.der.valor} = {nodo.valor}\n",
                "retorno",
            )
            self.txt_traza.see(tk.END)

    def _dibujar_nodo(self, nodo):
        rx, ry = 36, 22
        if nodo.n == 2:
            color = self.color_base_2
            texto_color = "#FFFFFF"
        elif nodo.n == 1:
            color = self.color_base_1
            texto_color = "#2B2D42"
        else:
            color = self.colores_nivel[nodo.nivel % len(self.colores_nivel)]
            texto_color = "#FFFFFF"

        # Sombra suave para efecto 3D infantil
        self._crear_rect_redondeado(
            nodo.x - rx + 3, nodo.y - ry + 4,
            nodo.x + rx + 3, nodo.y + ry + 4,
            r=20, fill="#DDE5EC", outline=""
        )

        # Burbuja principal
        self._crear_rect_redondeado(
            nodo.x - rx, nodo.y - ry,
            nodo.x + rx, nodo.y + ry,
            r=20, fill=color, outline="#FFFFFF", width=3
        )

        # Texto esc(n)
        self.canvas.create_text(
            nodo.x, nodo.y,
            text=f"esc({nodo.n})",
            font=("Comic Sans MS", 11, "bold"),
            fill=texto_color,
        )

    def _finalizar_dibujo(self):
        suma_str = " + ".join(str(v) for v in self.casos_base_encontrados)
        self.lbl_resultado.config(text=f"🎉 Resultado: {self.resultado_final}")
        self.lbl_suma.config(text=f"Suma casos base:\n{suma_str} = {self.resultado_final}")

        # Cartel de resultado en la parte inferior de la pizarra (como en la foto)
        cx = self.ancho_actual / 2
        cy = self.alto_pie + 18
        self._crear_rect_redondeado(
            cx - 145, cy - 24, cx + 145, cy + 24,
            r=20, fill="#FFE66D", outline="#FF595E", width=3
        )
        self.canvas.create_text(
            cx, cy,
            text=f"⭐ Resultado: {self.resultado_final} ⭐",
            font=("Comic Sans MS", 15, "bold"),
            fill="#FF595E",
        )

    def _crear_rect_redondeado(self, x1, y1, x2, y2, r=15, **kwargs):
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
