#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Definición de nodos del Árbol Sintáctico Abstracto (AST)
"""

from dataclasses import dataclass
from typing import List, Optional, Union


@dataclass
class ASTNode:
    """Nodo base del AST"""
    pass


# ==================== EXPRESIONES ====================

@dataclass
class Expresion(ASTNode):
    """Expresión genérica"""
    pass


@dataclass
class Numero(Expresion):
    """Número literal (entero o real)"""
    valor: str


@dataclass
class Variable(Expresion):
    """Variable"""
    nombre: str


@dataclass
class BinOp(Expresion):
    """Operación binaria (x + y, x * y, etc.)"""
    izq: Expresion
    op: str
    der: Expresion


@dataclass
class UnOp(Expresion):
    """Operación unaria"""
    op: str
    expr: Expresion


# ==================== INSTRUCCIONES ====================

@dataclass
class Instruccion(ASTNode):
    """Instrucción genérica"""
    pass


@dataclass
class Asignacion(Instruccion):
    """Asignación: var := expresion"""
    variable: str
    expresion: Expresion


@dataclass
class IfElse(Instruccion):
    """Condicional if-else"""
    condicion: 'Comparacion'
    ordenes_if: List[Instruccion]
    ordenes_else: Optional[List[Instruccion]] = None


@dataclass
class While(Instruccion):
    """Bucle while"""
    condicion: 'Comparacion'
    ordenes: List[Instruccion]


# ==================== COMPARACIONES ====================

@dataclass
class Comparacion(ASTNode):
    """Comparación: x = y, x < y, etc."""
    izq: Expresion
    operador: str
    der: Expresion


# ==================== DECLARACIONES ====================

@dataclass
class Declaracion(ASTNode):
    """Declaración de variable"""
    tipo: str  # "entero" o "real"
    variables: List[str]


# ==================== PROGRAMA ====================

@dataclass
class Programa(ASTNode):
    """Programa completo"""
    declaraciones: List[Declaracion]
    ordenes: List[Instruccion]
