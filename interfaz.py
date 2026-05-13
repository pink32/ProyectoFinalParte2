#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from compilador import Compilador


class CompiladorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Compilador - TAC")
        self.root.geometry("1000x700")
        self.compilador = Compilador()

        # Panel superior
        top = tk.Frame(root, bg='#2c3e50', pady=10)
        top.pack(fill=tk.X)

        tk.Label(top, text="COMPILADOR - GENERADOR TAC",
                font=("Arial", 14, "bold"), bg='#2c3e50', fg='white').pack()

        # Panel botones
        btn_frame = tk.Frame(root, bg='white', pady=10)
        btn_frame.pack(fill=tk.X)

        tk.Button(btn_frame, text="Cargar Archivo", command=self.cargar,
                 bg='#3498db', fg='white', font=("Arial", 10, "bold"),
                 padx=20, pady=8).pack(side=tk.LEFT, padx=10)

        tk.Button(btn_frame, text="Compilar", command=self.compilar,
                 bg='#27ae60', fg='white', font=("Arial", 10, "bold"),
                 padx=20, pady=8).pack(side=tk.LEFT, padx=10)

        tk.Button(btn_frame, text="Limpiar", command=self.limpiar,
                 bg='#95a5a6', fg='white', font=("Arial", 10, "bold"),
                 padx=20, pady=8).pack(side=tk.LEFT, padx=10)

        # Panel contenido
        content = tk.Frame(root)
        content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Entrada
        tk.Label(content, text="CODIGO FUENTE", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.entrada = scrolledtext.ScrolledText(content, height=15, width=50,
                                                  font=("Courier", 9))
        self.entrada.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Salida
        tk.Label(content, text="CODIGO TAC", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.salida = scrolledtext.ScrolledText(content, height=15, width=50,
                                                font=("Courier", 9), bg='#1e1e1e',
                                                fg='#00ff00')
        self.salida.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.salida.config(state=tk.DISABLED)

    def cargar(self):
        archivo = filedialog.askopenfilename(
            filetypes=[("Texto", "*.txt"), ("Todos", "*.*")],
            initialdir=os.path.dirname(__file__)
        )

        if archivo:
            try:
                with open(archivo, 'r', encoding='utf-8') as f:
                    contenido = f.read()
                self.entrada.delete(1.0, tk.END)
                self.entrada.insert(1.0, contenido)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar: {e}")

    def compilar(self):
        codigo = self.entrada.get(1.0, tk.END)

        if not codigo.strip():
            messagebox.showwarning("Advertencia", "Carga un archivo primero")
            return

        es_valido, mensaje, tac = self.compilador.compilar(codigo)

        self.salida.config(state=tk.NORMAL)
        self.salida.delete(1.0, tk.END)

        if es_valido:
            self.salida.insert(1.0, tac)
            messagebox.showinfo("Exito", mensaje)
        else:
            self.salida.insert(1.0, f"ERROR:\n{mensaje}")
            messagebox.showerror("Error", mensaje)

        self.salida.config(state=tk.DISABLED)

    def limpiar(self):
        self.entrada.delete(1.0, tk.END)
        self.salida.config(state=tk.NORMAL)
        self.salida.delete(1.0, tk.END)
        self.salida.config(state=tk.DISABLED)


if __name__ == '__main__':
    root = tk.Tk()
    app = CompiladorApp(root)
    root.mainloop()
