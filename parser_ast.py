#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Parser que genera Árbol Sintáctico Abstracto (AST)
Basado en el parser original con generación de nodos
"""

from typing import List, Optional
from parser import Lexer, Parser, TokenType, Token
from ast_nodes import (
    Programa, Declaracion, Instruccion, Asignacion, IfElse, While,
    Expresion, Numero, Variable, BinOp, UnOp, Comparacion
)


class ParserAST(Parser):
    """Parser que genera AST en lugar de solo validar"""

    def __init__(self, tokens: List[Token]):
        super().__init__(tokens)

    def parse_ast(self) -> Programa:
        """Parsea y retorna el AST del programa"""
        self.expect(TokenType.BEGIN)
        declaraciones = self.parse_declaraciones()
        ordenes = self.parse_ordenes()
        self.expect(TokenType.END)

        return Programa(declaraciones, ordenes)

    # ==================== DECLARACIONES ====================

    def parse_declaraciones(self) -> List[Declaracion]:
        """Parsea declaraciones y retorna lista"""
        declaraciones = []

        # Primera declaración
        decl = self.parse_declaracion()
        declaraciones.append(decl)

        # Consumir ; después de cada declaración
        if self.match(TokenType.SEMICOLON):
            self.advance()

        # Más declaraciones
        while self.match(TokenType.ENTERO, TokenType.REAL):
            decl = self.parse_declaracion()
            declaraciones.append(decl)

            if self.match(TokenType.SEMICOLON):
                self.advance()

        return declaraciones

    def parse_declaracion(self) -> Declaracion:
        """Parsea una declaración"""
        tipo_token = self.current_token
        self.tipo()
        variables = self.parse_lista_variables()

        return Declaracion(tipo_token.value, variables)

    def parse_lista_variables(self) -> List[str]:
        """Parsea lista de variables"""
        variables = []

        variables.append(self.current_token.value)
        self.expect(TokenType.IDENTIFIER)

        while self.match(TokenType.COMMA):
            self.advance()
            variables.append(self.current_token.value)
            self.expect(TokenType.IDENTIFIER)

        return variables

    # ==================== ÓRDENES ====================

    def parse_ordenes(self) -> List[Instruccion]:
        """Parsea órdenes y retorna lista"""
        ordenes = []

        orden = self.parse_orden()
        ordenes.append(orden)

        while self.match(TokenType.SEMICOLON):
            next_tok = self.peek()
            if not (next_tok and next_tok.type in (TokenType.IF, TokenType.WHILE, TokenType.IDENTIFIER)):
                break
            self.advance()  # consume ;
            orden = self.parse_orden()
            ordenes.append(orden)

        return ordenes

    def parse_orden(self) -> Instruccion:
        """Parsea una orden y retorna instrucción"""
        if self.match(TokenType.IF):
            return self.parse_if_else()
        elif self.match(TokenType.WHILE):
            return self.parse_while()
        elif self.match(TokenType.IDENTIFIER):
            return self.parse_asignacion()
        else:
            self.error("Se esperaba 'if', 'while' o un identificador")

    def parse_asignacion(self) -> Asignacion:
        """Parsea asignación: var := expresion"""
        var_nombre = self.current_token.value
        self.expect(TokenType.IDENTIFIER)
        self.expect(TokenType.ASSIGN)
        expr = self.parse_expresion_arit()

        return Asignacion(var_nombre, expr)

    def parse_if_else(self) -> IfElse:
        """Parsea if-else"""
        self.expect(TokenType.IF)
        self.expect(TokenType.LPAREN)
        condicion = self.parse_comparacion()
        self.expect(TokenType.RPAREN)

        ordenes_if = self.parse_ordenes()

        ordenes_else = None
        if self.match(TokenType.ELSE):
            self.advance()
            ordenes_else = self.parse_ordenes()

        self.expect(TokenType.END)

        return IfElse(condicion, ordenes_if, ordenes_else)

    def parse_while(self) -> While:
        """Parsea while"""
        self.expect(TokenType.WHILE)
        self.expect(TokenType.LPAREN)
        condicion = self.parse_comparacion()
        self.expect(TokenType.RPAREN)

        ordenes = self.parse_ordenes()

        self.expect(TokenType.ENDWHILE)

        return While(condicion, ordenes)

    # ==================== EXPRESIONES ====================

    def parse_comparacion(self) -> Comparacion:
        """Parsea comparación"""
        izq = self.parse_operador()
        op = self.current_token.value
        self.condicion_op()
        der = self.parse_operador()

        return Comparacion(izq, op, der)

    def parse_operador(self) -> Expresion:
        """Parsea operador (identificador o número)"""
        if self.match(TokenType.IDENTIFIER):
            nombre = self.current_token.value
            self.advance()
            return Variable(nombre)
        elif self.match(TokenType.NUMBER):
            valor = self.current_token.value
            self.advance()
            return Numero(valor)
        else:
            self.error("Se esperaba identificador o número")

    def parse_expresion_arit(self) -> Expresion:
        """Parsea expresión aritmética"""
        return self.parse_expr_arit_p()

    def parse_expr_arit_p(self) -> Expresion:
        """Parsea: término (+ | -) término ..."""
        izq = self.parse_termino()

        while self.match(TokenType.PLUS, TokenType.MINUS):
            op = self.current_token.value
            self.advance()
            der = self.parse_termino()
            izq = BinOp(izq, op, der)

        return izq

    def parse_termino(self) -> Expresion:
        """Parsea: factor (* | /) factor ..."""
        izq = self.parse_factor()

        while self.match(TokenType.MULT, TokenType.DIV):
            op = self.current_token.value
            self.advance()
            der = self.parse_factor()
            izq = BinOp(izq, op, der)

        return izq

    def parse_factor(self) -> Expresion:
        """Parsea: (expresion) | identificador | número"""
        if self.match(TokenType.LPAREN):
            self.advance()
            expr = self.parse_expresion_arit()
            self.expect(TokenType.RPAREN)
            return expr
        elif self.match(TokenType.IDENTIFIER):
            nombre = self.current_token.value
            self.advance()
            return Variable(nombre)
        elif self.match(TokenType.NUMBER):
            valor = self.current_token.value
            self.advance()
            return Numero(valor)
        else:
            self.error("Se esperaba '(', identificador o número")
