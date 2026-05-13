# Proyecto Final Parte 2 - Generador de Código de Tres Direcciones

## Descripción

Extensión de la Parte 1 que **reutiliza el parser descendente** para generar **Código de Tres Direcciones (TAC - Three-Address Code)**.

TAC es una representación intermedia que facilita:
- Optimización de código
- Detección de errores semánticos
- Generación de código máquina

---

## 📚 ¿Qué es Código de Tres Direcciones?

Cada instrucción tiene **máximo 3 operandos**:

```
resultado = operando1 operador operando2
```

### Ejemplo

**Código fuente:**
```
z := x + y * 2
```

**TAC generado:**
```
t1 = y * 2          (multiplicación primero - precedencia)
t2 = x + t1         (suma después)
z = t2              (asignación)
```

---

## 🏗️ Arquitectura

```
Código Fuente
     ↓
  LEXER (Tokenización)
     ↓
  PARSER (Análisis sintáctico)
     ↓
   AST (Árbol sintáctico abstracto)
     ↓
 TAC GENERATOR (Generador de código intermedio)
     ↓
  Código de Tres Direcciones
```

### Archivos nuevos:

- **`ast_nodes.py`** - Definición de nodos del AST
- **`parser_ast.py`** - Parser que genera AST
- **`tac_generator.py`** - Generador de TAC
- **`compilador.py`** - Integrador (Lexer + Parser AST + TAC Generator)
- **`gui_compilador.py`** - Interfaz gráfica mejorada

---

## 💻 Cómo Usar

### Opción 1: Interfaz Gráfica (RECOMENDADO)

```powershell
python gui_compilador.py
```

**Características:**
- Cargar código fuente
- Validar sintaxis
- Ver TAC generado en tiempo real
- Copiar/guardar TAC

### Opción 2: Línea de Comandos

```powershell
python compilador.py archivo.txt
```

### Opción 3: Como módulo Python

```python
from compilador import Compilador

compilador = Compilador()
es_valido, mensaje, tac = compilador.compilar(codigo_fuente)

if es_valido:
    print(tac)
```

---

## 📋 Ejemplo de Salida TAC

### Entrada:
```
begin
    entero x, y, z;
    
    x := 5;
    y := 3;
    z := x + y * 2;
    
    if (z > 10)
        x := x + 1
    end
end
```

### TAC Generado:
```
;; ========== DECLARACIONES ==========
decl x: entero
decl y: entero
decl z: entero

;; ========== CÓDIGO PRINCIPAL ==========
x = 5
y = 3
t1 = y * 2              ← Multiplicación primero (precedencia)
t2 = x + t1             ← Luego suma
z = t2                  ← Asignación
;; IF INICIO
if z <= 10 goto L1      ← Salto condicional negado
t3 = x + 1
x = t3
goto L2                 ← Salto incondicional
L1:                     ← Etiqueta else
L2:                     ← Etiqueta fin
;; IF FIN
```

---

## 🔄 Ejemplo: Bucle While

### Entrada:
```
while (y < 20)
    y := y + 1
endwhile
```

### TAC Generado:
```
L1:                     ← Etiqueta inicio
if y >= 20 goto L2      ← Condición negada
t1 = y + 1
y = t1
goto L1                 ← Volver al inicio
L2:                     ← Etiqueta fin
```

---

## 📊 Características Implementadas

✅ **Respeta precedencia de operadores**
- `*` y `/` antes que `+` y `-`
- Genera variables temporales para cada operación

✅ **Variables temporales automáticas**
- `t1`, `t2`, `t3`, etc.
- Una para cada subexpresión

✅ **Saltos condicionales**
- `if condicion goto etiqueta`
- Negación automática para lógica correcta

✅ **Etiquetas para control de flujo**
- `L1`, `L2`, `L3`, etc.
- Para if/else y while

✅ **Tabla de símbolos**
- Registra tipo de variables
- Validación de tipos

---

## 🎯 Cumplimiento del Requisito

✅ Reutiliza la Parte 1 completamente  
✅ Genera código de 3 direcciones  
✅ Maneja expresiones aritméticas  
✅ Maneja condicionales  
✅ Maneja bucles  
✅ Interfaz gráfica integrada  

---

## 📝 Archivos Incluidos

```
Parte 1 (Original):
├── parser.py
├── gui_parser.py
├── ANALISIS_GRAMATICA.md
├── README.md
└── ejemplo_*.txt

Parte 2 (Nueva):
├── ast_nodes.py           ← Nuevos nodos AST
├── parser_ast.py          ← Parser mejorado
├── tac_generator.py       ← Generador TAC
├── compilador.py          ← Compilador completo
├── gui_compilador.py      ← GUI mejorada
├── ejemplo_tac.txt        ← Ejemplo con TAC
└── README_PARTE2.md       ← Este archivo
```

---

## 🚀 Próximas Fases (Teóricas)

1. **Análisis Semántico** - Verificación de tipos
2. **Optimización** - Eliminar código muerto
3. **Generación de Código** - TAC → Código máquina
4. **Ligadura** - Conectar con librerías del SO

---

## ✨ Conclusión

La Parte 2 demuestra cómo un compilador real:
1. Parsea código fuente
2. Genera una representación intermedia (TAC)
3. Facilita optimización y generación de código

**Julio Esteban Valdés López**  
Proyecto Final Traductores de Lenguaje 2
