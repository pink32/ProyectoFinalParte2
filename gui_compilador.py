#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Interfaz Gráfica del Compilador (Parte 1 + Parte 2)
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from tkinter import ttk
import threading
import time
from compilador import Compilador


class CompiladorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Compilador - Traductor de Lenguaje 2")
        self.root.geometry("1500x900")
        self.root.configure(bg='#f0f0f0')

        self.archivo_actual = None
        self.contenido_actual = ""
        self.compilador = Compilador()

        self.crear_interfaz()

    def crear_interfaz(self):
        """Crea la interfaz principal"""

        # ==================== PANEL SUPERIOR ====================
        panel_superior = tk.Frame(self.root, bg='#2c3e50', height=80)
        panel_superior.pack(fill=tk.X, padx=0, pady=0)
        panel_superior.pack_propagate(False)

        titulo = tk.Label(
            panel_superior,
            text="🔧 COMPILADOR - ANALIZADOR SINTÁCTICO + GENERADOR TAC",
            font=("Arial", 16, "bold"),
            bg='#2c3e50',
            fg='white'
        )
        titulo.pack(pady=10)

        subtitulo = tk.Label(
            panel_superior,
            text="Análisis sintáctico descendente + Generación de Código de Tres Direcciones",
            font=("Arial", 10),
            bg='#2c3e50',
            fg='#ecf0f1'
        )
        subtitulo.pack(pady=5)

        # ==================== PANEL PRINCIPAL ====================
        panel_contenido = tk.Frame(self.root, bg='#f0f0f0')
        panel_contenido.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # ========== COLUMNA 1: ENTRADA ==========
        self.crear_panel_entrada(panel_contenido)

        # ========== COLUMNA 2: VALIDACIÓN ==========
        self.crear_panel_validacion(panel_contenido)

        # ========== COLUMNA 3: TAC ==========
        self.crear_panel_tac(panel_contenido)

        # ==================== PANEL INFERIOR ====================
        panel_inferior = tk.Frame(self.root, bg='#34495e', height=40)
        panel_inferior.pack(fill=tk.X, padx=0, pady=0)
        panel_inferior.pack_propagate(False)

        info_label = tk.Label(
            panel_inferior,
            text="Proyecto Final Parte 1 + 2 | Julio Esteban Valdés López",
            font=("Arial", 9),
            bg='#34495e',
            fg='#bdc3c7'
        )
        info_label.pack(pady=10)

    def crear_panel_entrada(self, parent):
        """Panel de entrada de código fuente"""
        panel = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        titulo = tk.Label(
            panel,
            text="📄 CÓDIGO FUENTE",
            font=("Arial", 12, "bold"),
            bg='#34495e',
            fg='white',
            pady=8
        )
        titulo.pack(fill=tk.X)

        # Botones
        panel_botones = tk.Frame(panel, bg='white')
        panel_botones.pack(fill=tk.X, padx=10, pady=10)

        btn_cargar = tk.Button(
            panel_botones,
            text="📂 Cargar",
            command=self.cargar_archivo,
            bg='#3498db',
            fg='white',
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8,
            relief=tk.FLAT,
            cursor="hand2"
        )
        btn_cargar.pack(side=tk.LEFT, padx=5)

        btn_limpiar = tk.Button(
            panel_botones,
            text="🗑️  Limpiar",
            command=self.limpiar,
            bg='#95a5a6',
            fg='white',
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8,
            relief=tk.FLAT,
            cursor="hand2"
        )
        btn_limpiar.pack(side=tk.LEFT, padx=5)

        self.label_archivo = tk.Label(
            panel,
            text="No hay archivo cargado",
            font=("Arial", 9),
            bg='white',
            fg='#7f8c8d',
            padx=10
        )
        self.label_archivo.pack(fill=tk.X, padx=10, pady=5)

        self.texto_entrada = scrolledtext.ScrolledText(
            panel,
            font=("Courier New", 10),
            bg='#ecf0f1',
            fg='#2c3e50',
            wrap=tk.WORD,
            padx=10,
            pady=10
        )
        self.texto_entrada.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.texto_entrada.config(state=tk.DISABLED)

    def crear_panel_validacion(self, parent):
        """Panel de validación sintáctica"""
        panel = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        titulo = tk.Label(
            panel,
            text="✓ VALIDACIÓN",
            font=("Arial", 12, "bold"),
            bg='#34495e',
            fg='white',
            pady=8
        )
        titulo.pack(fill=tk.X)

        # Botón compilar
        btn_compilar = tk.Button(
            panel,
            text="▶ COMPILAR",
            command=self.compilar_async,
            bg='#27ae60',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=30,
            pady=10,
            relief=tk.FLAT,
            cursor="hand2"
        )
        btn_compilar.pack(fill=tk.X, padx=10, pady=10)

        # Indicador
        self.label_compilando = tk.Label(
            panel,
            text="",
            font=("Arial", 9),
            bg='white',
            fg='#f39c12'
        )
        self.label_compilando.pack(pady=5)

        self.progress = ttk.Progressbar(
            panel,
            mode='indeterminate'
        )
        self.progress.pack(fill=tk.X, padx=10, pady=5)

        # Panel resultado
        self.panel_validacion = tk.Frame(panel, bg='#ecf0f1', relief=tk.SUNKEN, bd=1)
        self.panel_validacion.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.label_estado = tk.Label(
            self.panel_validacion,
            text="⏳ En espera de compilación",
            font=("Arial", 11, "bold"),
            bg='#ecf0f1',
            fg='#95a5a6',
            wraplength=250,
            justify=tk.LEFT,
            padx=10,
            pady=10
        )
        self.label_estado.pack(fill=tk.X)

        sep = ttk.Separator(self.panel_validacion, orient=tk.HORIZONTAL)
        sep.pack(fill=tk.X, padx=10, pady=5)

        self.texto_validacion = scrolledtext.ScrolledText(
            self.panel_validacion,
            font=("Courier New", 9),
            bg='white',
            fg='#2c3e50',
            wrap=tk.WORD,
            padx=10,
            pady=10,
            height=20
        )
        self.texto_validacion.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.texto_validacion.config(state=tk.DISABLED)

    def crear_panel_tac(self, parent):
        """Panel de código de tres direcciones"""
        panel = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        titulo = tk.Label(
            panel,
            text="⚙️  CÓDIGO DE TRES DIRECCIONES (TAC)",
            font=("Arial", 12, "bold"),
            bg='#34495e',
            fg='white',
            pady=8
        )
        titulo.pack(fill=tk.X)

        # Panel botones
        panel_botones = tk.Frame(panel, bg='white')
        panel_botones.pack(fill=tk.X, padx=10, pady=10)

        btn_copiar = tk.Button(
            panel_botones,
            text="📋 Copiar",
            command=self.copiar_tac,
            bg='#9b59b6',
            fg='white',
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8,
            relief=tk.FLAT,
            cursor="hand2"
        )
        btn_copiar.pack(side=tk.LEFT, padx=5)

        btn_guardar = tk.Button(
            panel_botones,
            text="💾 Guardar",
            command=self.guardar_tac,
            bg='#16a085',
            fg='white',
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8,
            relief=tk.FLAT,
            cursor="hand2"
        )
        btn_guardar.pack(side=tk.LEFT, padx=5)

        self.label_tac_info = tk.Label(
            panel,
            text="Sin código TAC aún",
            font=("Arial", 9),
            bg='white',
            fg='#7f8c8d',
            padx=10
        )
        self.label_tac_info.pack(fill=tk.X, padx=10, pady=5)

        self.texto_tac = scrolledtext.ScrolledText(
            panel,
            font=("Courier New", 9),
            bg='#1e1e1e',
            fg='#00ff00',
            wrap=tk.WORD,
            padx=10,
            pady=10
        )
        self.texto_tac.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.texto_tac.config(state=tk.DISABLED)

    def cargar_archivo(self):
        """Carga un archivo"""
        archivo = filedialog.askopenfilename(
            title="Selecciona archivo fuente",
            filetypes=[("Archivos txt", "*.txt"), ("Todos", "*.*")],
            initialdir=r"C:\Users\Admin\OneDrive - Tecno Office\Escritorio\2026A\Traductores 2\ProyectoFinalParte1"
        )

        if archivo:
            try:
                with open(archivo, 'r', encoding='utf-8') as f:
                    contenido = f.read()

                self.archivo_actual = archivo
                self.contenido_actual = contenido

                nombre = archivo.split('\\')[-1]
                self.label_archivo.config(text=f"✓ {nombre}", fg='#27ae60')

                self.texto_entrada.config(state=tk.NORMAL)
                self.texto_entrada.delete(1.0, tk.END)
                self.texto_entrada.insert(1.0, contenido)
                self.texto_entrada.config(state=tk.DISABLED)

                self.limpiar_salida()

            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar: {str(e)}")

    def compilar_async(self):
        """Compila en thread separado"""
        if not self.contenido_actual:
            messagebox.showwarning("Advertencia", "Carga un archivo primero")
            return

        btn = self.root.nametowidget(self.root.children)[list(self.root.children.keys())[0]]
        self.progress.start()
        self.label_compilando.config(text="⏳ Compilando...")

        thread = threading.Thread(target=self.compilar)
        thread.start()

    def compilar(self):
        """Realiza la compilación"""
        try:
            time.sleep(0.5)

            es_valido, mensaje, tac = self.compilador.compilar(self.contenido_actual)

            if es_valido:
                self.mostrar_exito(mensaje, tac)
            else:
                self.mostrar_error(mensaje)

        finally:
            self.progress.stop()
            self.label_compilando.config(text="")

    def mostrar_exito(self, mensaje: str, tac: str):
        """Muestra compilación exitosa"""
        resultado = f"""
COMPILACIÓN EXITOSA
{'='*40}

{mensaje}

INFORMACIÓN:
- Análisis léxico: OK
- Análisis sintáctico: OK
- Generación de AST: OK
- Generación de TAC: OK

El código ha sido compilado exitosamente.
        """

        self.texto_validacion.config(state=tk.NORMAL)
        self.texto_validacion.delete(1.0, tk.END)
        self.texto_validacion.insert(1.0, resultado)
        self.texto_validacion.config(state=tk.DISABLED)

        self.label_estado.config(
            text="✓ COMPILACIÓN EXITOSA",
            fg='white',
            bg='#27ae60'
        )
        self.panel_validacion.config(bg='#d5f4e6')

        # Mostrar TAC
        self.texto_tac.config(state=tk.NORMAL)
        self.texto_tac.delete(1.0, tk.END)
        self.texto_tac.insert(1.0, tac)
        self.texto_tac.config(state=tk.DISABLED)

        self.label_tac_info.config(
            text=f"✓ {len(tac.splitlines())} líneas de TAC generado",
            fg='#27ae60'
        )

    def mostrar_error(self, mensaje: str):
        """Muestra error de compilación"""
        resultado = f"""
ERROR DE COMPILACIÓN
{'='*40}

{mensaje}

Revisa la sintaxis del programa.
        """

        self.texto_validacion.config(state=tk.NORMAL)
        self.texto_validacion.delete(1.0, tk.END)
        self.texto_validacion.insert(1.0, resultado)
        self.texto_validacion.config(state=tk.DISABLED)

        self.label_estado.config(
            text="✗ ERROR DE COMPILACIÓN",
            fg='white',
            bg='#e74c3c'
        )
        self.panel_validacion.config(bg='#fadbd8')

        self.texto_tac.config(state=tk.NORMAL)
        self.texto_tac.delete(1.0, tk.END)
        self.texto_tac.config(state=tk.DISABLED)

    def copiar_tac(self):
        """Copia TAC al portapapeles"""
        tac = self.texto_tac.get(1.0, tk.END)
        if tac.strip():
            self.root.clipboard_clear()
            self.root.clipboard_append(tac)
            messagebox.showinfo("Éxito", "TAC copiado al portapapeles")

    def guardar_tac(self):
        """Guarda TAC en archivo"""
        archivo = filedialog.asksaveasfilename(
            defaultextension=".tac",
            filetypes=[("TAC files", "*.tac"), ("Text files", "*.txt")]
        )

        if archivo:
            try:
                tac = self.texto_tac.get(1.0, tk.END)
                with open(archivo, 'w', encoding='utf-8') as f:
                    f.write(tac)
                messagebox.showinfo("Éxito", f"TAC guardado en {archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")

    def limpiar(self):
        """Limpia todo"""
        self.archivo_actual = None
        self.contenido_actual = ""
        self.label_archivo.config(text="No hay archivo cargado", fg='#7f8c8d')

        self.texto_entrada.config(state=tk.NORMAL)
        self.texto_entrada.delete(1.0, tk.END)
        self.texto_entrada.config(state=tk.DISABLED)

        self.limpiar_salida()

    def limpiar_salida(self):
        """Limpia la salida"""
        self.label_estado.config(
            text="⏳ En espera de compilación",
            fg='#95a5a6',
            bg='#ecf0f1'
        )
        self.panel_validacion.config(bg='#ecf0f1')

        self.texto_validacion.config(state=tk.NORMAL)
        self.texto_validacion.delete(1.0, tk.END)
        self.texto_validacion.config(state=tk.DISABLED)

        self.texto_tac.config(state=tk.NORMAL)
        self.texto_tac.delete(1.0, tk.END)
        self.texto_tac.config(state=tk.DISABLED)

        self.label_tac_info.config(text="Sin código TAC aún", fg='#7f8c8d')


def main():
    root = tk.Tk()
    gui = CompiladorGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
