#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from compilador import Compilador

print("\n" + "="*60)
print("COMPILADOR - TAC")
print("="*60 + "\n")

if len(sys.argv) > 1:
    archivo = sys.argv[1]
else:
    archivo = input("Archivo: ").strip()

if not os.path.exists(archivo):
    print(f"ERROR: No existe {archivo}\n")
    sys.exit(1)

with open(archivo, 'r', encoding='utf-8') as f:
    codigo = f.read()

print(f"Compilando: {archivo}\n")

compilador = Compilador()
es_valido, mensaje, tac = compilador.compilar(codigo)

print(mensaje)

if es_valido:
    print("\n" + "="*60)
    print("CODIGO TAC")
    print("="*60)
    print(tac)
    print("="*60 + "\n")
else:
    print()
    sys.exit(1)
