#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de Código de Tres Direcciones (TAC)
Three-Address Code Generator
"""

from typing import List, Dict, Tuple, Optional
from ast_nodes import (
    Programa, Declaracion, Instruccion, Asignacion, IfElse, While,
    Expresion, Numero, Variable, BinOp, UnOp, Comparacion
)


class TACGenerator:
    """Generador de Código de Tres Direcciones"""

    def __init__(self):
        self.codigo_tac: List[str] = []
        self.contador_temporal = 0
        self.contador_etiqueta = 0
        self.tabla_simbolos: Dict[str, str] = {}  # variable -> tipo

    def nuevo_temporal(self) -> str:
        """Genera un nuevo nombre de variable temporal"""
        self.contador_temporal += 1
        return f"t{self.contador_temporal}"

    def nueva_etiqueta(self) -> str:
        """Genera una nueva etiqueta"""
        self.contador_etiqueta += 1
        return f"L{self.contador_etiqueta}"

    def emitir(self, instruccion: str):
        """Emite una instrucción de TAC"""
        self.codigo_tac.append(instruccion)

    def generar(self, programa: Programa) -> List[str]:
        """Genera código de tres direcciones para un programa"""
        self.codigo_tac.clear()
        self.contador_temporal = 0
        self.contador_etiqueta = 0

        # Procesar declaraciones
        self.procesar_declaraciones(programa.declaraciones)

        # Procesar órdenes
        self.procesar_ordenes(programa.ordenes)

        return self.codigo_tac

    def procesar_declaraciones(self, declaraciones: List[Declaracion]):
        """Procesa las declaraciones y construye tabla de símbolos"""
        self.emitir(";; ========== DECLARACIONES ==========")

        for decl in declaraciones:
            for var in decl.variables:
                self.tabla_simbolos[var] = decl.tipo
                self.emitir(f"decl {var}: {decl.tipo}")

        self.emitir("")

    def procesar_ordenes(self, ordenes: List[Instruccion]):
        """Procesa las órdenes (instrucciones)"""
        self.emitir(";; ========== CÓDIGO PRINCIPAL ==========")

        for orden in ordenes:
            self.procesar_orden(orden)

        self.emitir("")

    def procesar_orden(self, orden: Instruccion):
        """Procesa una orden individual"""
        if isinstance(orden, Asignacion):
            self.procesar_asignacion(orden)
        elif isinstance(orden, IfElse):
            self.procesar_if_else(orden)
        elif isinstance(orden, While):
            self.procesar_while(orden)

    def procesar_asignacion(self, asignacion: Asignacion):
        """Procesa una asignación: var := expresion"""
        temp, _ = self.procesar_expresion(asignacion.expresion)
        self.emitir(f"{asignacion.variable} = {temp}")

    def procesar_expresion(self, expr: Expresion) -> Tuple[str, str]:
        """Procesa una expresión y retorna (variable_resultado, tipo)"""

        if isinstance(expr, Numero):
            # Número literal
            return expr.valor, self.obtener_tipo_numero(expr.valor)

        elif isinstance(expr, Variable):
            # Variable
            tipo = self.tabla_simbolos.get(expr.nombre, "desconocido")
            return expr.nombre, tipo

        elif isinstance(expr, BinOp):
            # Operación binaria: izq op der
            return self.procesar_binop(expr)

        elif isinstance(expr, UnOp):
            # Operación unaria
            return self.procesar_unop(expr)

        return "", "desconocido"

    def procesar_binop(self, binop: BinOp) -> Tuple[str, str]:
        """Procesa operación binaria"""
        # Procesar operando izquierdo
        izq_temp, izq_tipo = self.procesar_expresion(binop.izq)

        # Procesar operando derecho
        der_temp, der_tipo = self.procesar_expresion(binop.der)

        # Crear variable temporal para resultado
        resultado = self.nuevo_temporal()
        tipo_resultado = self.obtener_tipo_resultado(izq_tipo, der_tipo, binop.op)

        # Emitir instrucción de tres direcciones
        self.emitir(f"{resultado} = {izq_temp} {binop.op} {der_temp}")

        return resultado, tipo_resultado

    def procesar_unop(self, unop: UnOp) -> Tuple[str, str]:
        """Procesa operación unaria"""
        operando, tipo_operando = self.procesar_expresion(unop.expr)
        resultado = self.nuevo_temporal()

        self.emitir(f"{resultado} = {unop.op} {operando}")

        return resultado, tipo_operando

    def procesar_if_else(self, if_else: IfElse):
        """Procesa condicional if-else"""
        etiqueta_else = self.nueva_etiqueta()
        etiqueta_fin = self.nueva_etiqueta()

        # Procesar condición
        self.emitir(f";; IF INICIO")
        self.procesar_comparacion(if_else.condicion, etiqueta_else, es_negada=True)

        # Código del IF
        for orden in if_else.ordenes_if:
            self.procesar_orden(orden)

        self.emitir(f"goto {etiqueta_fin}")

        # Código del ELSE
        if if_else.ordenes_else:
            self.emitir(f"{etiqueta_else}:")
            for orden in if_else.ordenes_else:
                self.procesar_orden(orden)
        else:
            self.emitir(f"{etiqueta_else}:")

        self.emitir(f"{etiqueta_fin}:")
        self.emitir(f";; IF FIN")
        self.emitir("")

    def procesar_while(self, while_loop: While):
        """Procesa bucle while"""
        etiqueta_inicio = self.nueva_etiqueta()
        etiqueta_fin = self.nueva_etiqueta()

        self.emitir(f";; WHILE INICIO")
        self.emitir(f"{etiqueta_inicio}:")

        # Procesar condición
        self.procesar_comparacion(while_loop.condicion, etiqueta_fin, es_negada=True)

        # Código del cuerpo
        for orden in while_loop.ordenes:
            self.procesar_orden(orden)

        self.emitir(f"goto {etiqueta_inicio}")
        self.emitir(f"{etiqueta_fin}:")
        self.emitir(f";; WHILE FIN")
        self.emitir("")

    def procesar_comparacion(self, comp: Comparacion, etiqueta_destino: str, es_negada: bool = False):
        """Procesa una comparación y emite salto condicional"""
        izq_temp, _ = self.procesar_expresion(comp.izq)
        der_temp, _ = self.procesar_expresion(comp.der)

        # Mapeo de operadores negados
        op_negado = {
            '=': '!=',
            '!=': '=',
            '<': '>=',
            '>': '<=',
            '<=': '>',
            '>=': '<',
        }

        operador = op_negado.get(comp.operador, comp.operador) if es_negada else comp.operador

        self.emitir(f"if {izq_temp} {operador} {der_temp} goto {etiqueta_destino}")

    def obtener_tipo_numero(self, numero: str) -> str:
        """Determina si un número es entero o real"""
        if '.' in numero:
            return "real"
        return "entero"

    def obtener_tipo_resultado(self, tipo1: str, tipo2: str, operador: str) -> str:
        """Determina el tipo del resultado de una operación"""
        if tipo1 == "real" or tipo2 == "real":
            return "real"
        return "entero"

    def obtener_codigo_tac(self) -> str:
        """Retorna el código de tres direcciones formateado"""
        return "\n".join(self.codigo_tac)
