#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizador Sintáctico Descendente Recursivo
Gramática del Lenguaje de Programación - Corregida
Proyecto Final Parte 1 - Traductores de Lenguaje 2
"""

import sys
import re
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional, Tuple


class TokenType(Enum):
    # Palabras clave
    BEGIN = auto()
    END = auto()
    ENTERO = auto()
    REAL = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    ENDWHILE = auto()

    # Operadores y símbolos
    SEMICOLON = auto()      # ;
    COMMA = auto()          # ,
    ASSIGN = auto()         # :=
    LPAREN = auto()         # (
    RPAREN = auto()         # )
    DOT = auto()            # .
    PLUS = auto()           # +
    MINUS = auto()          # -
    MULT = auto()           # *
    DIV = auto()            # /
    EQ = auto()             # =
    LTE = auto()            # <=
    GTE = auto()            # >=
    NEQ = auto()            # ≠ o !=
    LT = auto()             # <
    GT = auto()             # >

    # Tipos de datos
    IDENTIFIER = auto()
    NUMBER = auto()

    # Fin de archivo
    EOF = auto()

    # Error
    ERROR = auto()


@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int


class Lexer:
    """Analizador léxico - Tokeniza la entrada"""

    KEYWORDS = {
        'begin': TokenType.BEGIN,
        'end': TokenType.END,
        'entero': TokenType.ENTERO,
        'real': TokenType.REAL,
        'if': TokenType.IF,
        'else': TokenType.ELSE,
        'while': TokenType.WHILE,
        'endwhile': TokenType.ENDWHILE,
    }

    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []

    def error(self, msg: str):
        raise SyntaxError(f"Error léxico en línea {self.line}, columna {self.column}: {msg}")

    def peek(self, offset=0):
        pos = self.pos + offset
        return self.text[pos] if pos < len(self.text) else None

    def advance(self):
        if self.pos < len(self.text):
            if self.text[self.pos] == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            self.pos += 1

    def skip_whitespace(self):
        while self.peek() and self.peek() in ' \t\n\r':
            self.advance()

    def read_identifier_or_keyword(self):
        start_pos = self.pos
        start_col = self.column

        while self.peek() and (self.peek().isalnum() or self.peek() == '_'):
            self.advance()

        value = self.text[start_pos:self.pos]
        token_type = self.KEYWORDS.get(value, TokenType.IDENTIFIER)
        return Token(token_type, value, self.line, start_col)

    def read_number(self):
        start_pos = self.pos
        start_col = self.column

        # Leer parte entera
        while self.peek() and self.peek().isdigit():
            self.advance()

        # Verificar si hay parte decimal
        if self.peek() == '.' and self.peek(1) and self.peek(1).isdigit():
            self.advance()  # pasar el punto
            while self.peek() and self.peek().isdigit():
                self.advance()

        value = self.text[start_pos:self.pos]
        return Token(TokenType.NUMBER, value, self.line, start_col)

    def tokenize(self) -> List[Token]:
        while self.pos < len(self.text):
            self.skip_whitespace()

            if self.pos >= len(self.text):
                break

            ch = self.peek()
            col = self.column

            # Identificadores y palabras clave
            if ch.isalpha() or ch == '_':
                self.tokens.append(self.read_identifier_or_keyword())

            # Números
            elif ch.isdigit():
                self.tokens.append(self.read_number())

            # Operadores y símbolos
            elif ch == ';':
                self.advance()
                self.tokens.append(Token(TokenType.SEMICOLON, ';', self.line, col))

            elif ch == ',':
                self.advance()
                self.tokens.append(Token(TokenType.COMMA, ',', self.line, col))

            elif ch == '(':
                self.advance()
                self.tokens.append(Token(TokenType.LPAREN, '(', self.line, col))

            elif ch == ')':
                self.advance()
                self.tokens.append(Token(TokenType.RPAREN, ')', self.line, col))

            elif ch == '.':
                self.advance()
                self.tokens.append(Token(TokenType.DOT, '.', self.line, col))

            elif ch == '+':
                self.advance()
                self.tokens.append(Token(TokenType.PLUS, '+', self.line, col))

            elif ch == '-':
                self.advance()
                if self.peek() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.ASSIGN, ':=', self.line, col))
                else:
                    self.tokens.append(Token(TokenType.MINUS, '-', self.line, col))

            elif ch == '*':
                self.advance()
                self.tokens.append(Token(TokenType.MULT, '*', self.line, col))

            elif ch == '/':
                self.advance()
                self.tokens.append(Token(TokenType.DIV, '/', self.line, col))

            elif ch == '=':
                self.advance()
                self.tokens.append(Token(TokenType.EQ, '=', self.line, col))

            elif ch == '<':
                self.advance()
                if self.peek() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.LTE, '<=', self.line, col))
                else:
                    self.tokens.append(Token(TokenType.LT, '<', self.line, col))

            elif ch == '>':
                self.advance()
                if self.peek() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.GTE, '>=', self.line, col))
                else:
                    self.tokens.append(Token(TokenType.GT, '>', self.line, col))

            elif ch == '!':
                self.advance()
                if self.peek() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.NEQ, '!=', self.line, col))
                else:
                    self.error(f"Carácter inesperado: '!'")

            elif ch == ':':
                self.advance()
                if self.peek() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.ASSIGN, ':=', self.line, col))
                else:
                    self.error(f"Se esperaba ':=' pero se encontró ':'")

            else:
                self.error(f"Carácter no reconocido: '{ch}'")

        self.tokens.append(Token(TokenType.EOF, '', self.line, self.column))
        return self.tokens


class Parser:
    """Analizador Sintáctico Descendente Recursivo"""

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.current_token = tokens[0] if tokens else None

    def error(self, msg: str) -> None:
        token = self.current_token
        raise SyntaxError(
            f"Error sintáctico en línea {token.line}, columna {token.column}: {msg}\n"
            f"Token encontrado: '{token.value}' (tipo: {token.type.name})"
        )

    def advance(self) -> None:
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
            self.current_token = self.tokens[self.pos]

    def peek(self, offset=1) -> Optional[Token]:
        pos = self.pos + offset
        return self.tokens[pos] if pos < len(self.tokens) else None

    def expect(self, token_type: TokenType) -> Token:
        if self.current_token.type != token_type:
            self.error(f"Se esperaba '{token_type.name}' pero se encontró '{self.current_token.value}'")
        token = self.current_token
        self.advance()
        return token

    def match(self, *token_types: TokenType) -> bool:
        return self.current_token.type in token_types

    def parse(self) -> bool:
        """Inicia el análisis sintáctico"""
        try:
            self.programa()
            if self.current_token.type != TokenType.EOF:
                self.error("Se esperaba fin de archivo")
            return True
        except SyntaxError:
            raise

    # ==================== REGLAS GRAMATICALES ====================

    def programa(self) -> None:
        """<programa> → begin <declaraciones> <órdenes> end"""
        self.expect(TokenType.BEGIN)
        self.declaraciones()
        self.ordenes()
        self.expect(TokenType.END)

    def declaraciones(self) -> None:
        """<declaraciones> → <declaración> <declaraciones'>"""
        self.declaracion()
        self.declaraciones_p()

    def declaraciones_p(self) -> None:
        """<declaraciones'> → ; <declaración> <declaraciones'> | ; | ε"""
        if self.match(TokenType.SEMICOLON):
            self.advance()
            if self.match(TokenType.ENTERO, TokenType.REAL):
                self.declaracion()
                self.declaraciones_p()

    def declaracion(self) -> None:
        """<declaración> → <tipo> <lista_variables>"""
        self.tipo()
        self.lista_variables()

    def tipo(self) -> None:
        """<tipo> → entero | real"""
        if self.match(TokenType.ENTERO, TokenType.REAL):
            self.advance()
        else:
            self.error("Se esperaba 'entero' o 'real'")

    def lista_variables(self) -> None:
        """<lista_variables> → <identificador> <lista_variables'>"""
        self.identificador()
        self.lista_variables_p()

    def lista_variables_p(self) -> None:
        """<lista_variables'> → , <identificador> <lista_variables'> | ε"""
        while self.match(TokenType.COMMA):
            self.advance()
            self.identificador()

    def identificador(self) -> None:
        """<identificador> → letra <identificador'>"""
        self.expect(TokenType.IDENTIFIER)

    def ordenes(self) -> None:
        """<órdenes> → <orden> <órdenes'>"""
        self.orden()
        self.ordenes_p()

    def ordenes_p(self) -> None:
        """<órdenes'> → ; <orden> <órdenes'> | ; | ε"""
        if self.match(TokenType.SEMICOLON):
            self.advance()
            if self.match(TokenType.IF, TokenType.WHILE, TokenType.IDENTIFIER):
                self.orden()
                self.ordenes_p()

    def orden(self) -> None:
        """<orden> → <condición> | <bucle_while> | <asignar>"""
        if self.match(TokenType.IF):
            self.condicion()
        elif self.match(TokenType.WHILE):
            self.bucle_while()
        elif self.match(TokenType.IDENTIFIER):
            self.asignar()
        else:
            self.error("Se esperaba 'if', 'while' o un identificador")

    def condicion(self) -> None:
        """<condición> → if (<comparación>) <órdenes> <condición'>"""
        self.expect(TokenType.IF)
        self.expect(TokenType.LPAREN)
        self.comparacion()
        self.expect(TokenType.RPAREN)
        self.ordenes()
        self.condicion_p()

    def condicion_p(self) -> None:
        """<condición'> → else <órdenes> end | end"""
        if self.match(TokenType.ELSE):
            self.advance()
            self.ordenes()
        self.expect(TokenType.END)

    def comparacion(self) -> None:
        """<comparación> → <operador> <condición_op> <operador>"""
        self.operador()
        self.condicion_op()
        self.operador()

    def condicion_op(self) -> None:
        """<condición_op> → = | <= | >= | ≠ | < | >"""
        if self.match(TokenType.EQ, TokenType.LTE, TokenType.GTE,
                      TokenType.NEQ, TokenType.LT, TokenType.GT):
            self.advance()
        else:
            self.error("Se esperaba operador de comparación (=, <=, >=, ≠, <, >)")

    def operador(self) -> None:
        """<operador> → <identificador> | <números>"""
        if self.match(TokenType.IDENTIFIER):
            self.identificador()
        elif self.match(TokenType.NUMBER):
            self.numeros()
        else:
            self.error("Se esperaba identificador o número")

    def numeros(self) -> None:
        """<números> → <número_entero> <números'>"""
        self.numero_entero()
        # números' es epsilon en este contexto

    def numero_entero(self) -> None:
        """<número_entero> → número <número_entero'>"""
        self.expect(TokenType.NUMBER)

    def bucle_while(self) -> None:
        """<bucle_while> → while (<comparación>) <órdenes> endwhile"""
        self.expect(TokenType.WHILE)
        self.expect(TokenType.LPAREN)
        self.comparacion()
        self.expect(TokenType.RPAREN)
        self.ordenes()
        self.expect(TokenType.ENDWHILE)

    def asignar(self) -> None:
        """<asignar> → <identificador> := <expresión_arit>"""
        self.identificador()
        self.expect(TokenType.ASSIGN)
        self.expresion_arit()

    def expresion_arit(self) -> None:
        """<expresión_arit> → <término> <expr_arit'>"""
        self.termino()
        self.expr_arit_p()

    def expr_arit_p(self) -> None:
        """<expr_arit'> → (+ | -) <término> <expr_arit'> | ε"""
        while self.match(TokenType.PLUS, TokenType.MINUS):
            self.advance()
            self.termino()

    def termino(self) -> None:
        """<término> → <factor> <término'>"""
        self.factor()
        self.termino_p()

    def termino_p(self) -> None:
        """<término'> → (* | /) <factor> <término'> | ε"""
        while self.match(TokenType.MULT, TokenType.DIV):
            self.advance()
            self.factor()

    def factor(self) -> None:
        """<factor> → ( <expresión_arit> ) | <identificador> | <números>"""
        if self.match(TokenType.LPAREN):
            self.advance()
            self.expresion_arit()
            self.expect(TokenType.RPAREN)
        elif self.match(TokenType.IDENTIFIER):
            self.identificador()
        elif self.match(TokenType.NUMBER):
            self.numeros()
        else:
            self.error("Se esperaba '(', identificador o número")


def analyze_file(filename: str) -> Tuple[bool, str]:
    """Analiza un archivo y retorna (es_válido, mensaje)"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()

        # Tokenizar
        lexer = Lexer(content)
        tokens = lexer.tokenize()

        # Parsear
        parser = Parser(tokens)
        parser.parse()

        return True, "[VALIDO] El programa es sintacticamente valido"

    except SyntaxError as e:
        return False, f"[ERROR] {str(e)}"
    except FileNotFoundError:
        return False, f"[ERROR] No se encontro el archivo '{filename}'"
    except Exception as e:
        return False, f"[ERROR] Error inesperado: {str(e)}"


def main():
    if len(sys.argv) < 2:
        print("Uso: python parser.py <archivo_fuente>")
        print("\nEjemplo:")
        print("  python parser.py programa.txt")
        sys.exit(1)

    filename = sys.argv[1]
    is_valid, message = analyze_file(filename)

    print(message)
    sys.exit(0 if is_valid else 1)


if __name__ == '__main__':
    main()
