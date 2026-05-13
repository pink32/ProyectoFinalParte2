#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Compilador completo: Lexer -> Parser -> AST -> TAC
"""

from parser import Lexer
from parser_ast import ParserAST
from tac_generator import TACGenerator
from typing import Tuple


class Compilador:
    """Compilador que genera código de tres direcciones"""

    def __init__(self):
        self.codigo_tac = ""
        self.ast = None
        self.errores = []

    def compilar(self, codigo_fuente: str) -> Tuple[bool, str, str]:
        """
        Compila código fuente a TAC
        Retorna: (es_válido, mensaje_resultado, código_tac)
        """
        try:
            # Fase 1: Análisis léxico
            lexer = Lexer(codigo_fuente)
            tokens = lexer.tokenize()

            # Fase 2: Análisis sintáctico y generación de AST
            parser = ParserAST(tokens)
            self.ast = parser.parse_ast()

            # Fase 3: Generación de código de tres direcciones
            generador = TACGenerator()
            lineas_tac = generador.generar(self.ast)
            self.codigo_tac = "\n".join(lineas_tac)

            mensaje = "[EXITO] Compilacion exitosa - Codigo de 3 direcciones generado"
            return True, mensaje, self.codigo_tac

        except SyntaxError as e:
            mensaje = f"[ERROR] Error de compilacion: {str(e)}"
            return False, mensaje, ""
        except Exception as e:
            mensaje = f"[ERROR] Error inesperado: {str(e)}"
            return False, mensaje, ""

    def obtener_resumen_ast(self) -> str:
        """Retorna un resumen del AST"""
        if not self.ast:
            return "AST no disponible"

        resumen = "RESUMEN DEL AST:\n"
        resumen += f"Declaraciones: {len(self.ast.declaraciones)}\n"
        resumen += f"Órdenes: {len(self.ast.ordenes)}\n"

        for decl in self.ast.declaraciones:
            resumen += f"  - {decl.tipo}: {', '.join(decl.variables)}\n"

        return resumen


def analizar_archivo(ruta_archivo: str) -> Tuple[bool, str, str]:
    """Analiza un archivo y retorna el TAC"""
    try:
        with open(ruta_archivo, 'r', encoding='utf-8') as f:
            codigo = f.read()

        compilador = Compilador()
        es_valido, mensaje, tac = compilador.compilar(codigo)

        return es_valido, mensaje, tac

    except FileNotFoundError:
        return False, f"Archivo no encontrado: {ruta_archivo}", ""
    except Exception as e:
        return False, f"Error: {str(e)}", ""


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Uso: python compilador.py <archivo>")
        sys.exit(1)

    es_valido, mensaje, tac = analizar_archivo(sys.argv[1])
    print(mensaje)
    if es_valido:
        print("\n" + "="*50)
        print("CÓDIGO DE TRES DIRECCIONES (TAC)")
        print("="*50)
        print(tac)
    sys.exit(0 if es_valido else 1)
