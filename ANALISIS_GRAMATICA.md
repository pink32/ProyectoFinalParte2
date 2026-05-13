# ANÁLISIS DE LA GRAMÁTICA 2.1
## Eliminación de Recursión por la Izquierda y Ambigüedades

---

## 1. GRAMÁTICA ORIGINAL

```
<programa> → begin <declaraciones> <órdenes> end
<declaraciones> → <declaración>; | <declaración>; <declaraciones>
<declaración> → <tipo> <lista_variables>
<tipo> → entero | real
<lista_variables> → <identificador> | <identificador>, <lista_variables>
<identificador> → <letra> | <letra> <resto_letras>
<letra> → A|B|C|...|Z|a|b|c|...|z
<resto_letras> → <letraN> | <letraN> <resto_letras>
<letraN> → A|B|C|...|Z|a|b|c|...|z|0|1|...|9
<órdenes> → <orden>; | <orden>; <órdenes>
<orden> → <condición> | <bucle_while> | <asignar>
<condición> → if (<comparación>) <órdenes> end | if (<comparación>) <órdenes> else <órdenes> end
<comparación> → <operador> <condición_op> <operador>
<condición_op> → = | <= | >= | ≠ | < | >
<operador> → <identificador> | <números>
<números> → <número_entero> | <número_real>
<número_entero> → <número> | <número> <número_entero>
<número> → 0|1|2|3|4|5|6|7|8|9
<número_real> → <número_entero>. <número_entero>
<bucle_while> → while (<comparación>) <órdenes> endwhile
<asignar> → <identificador> := <expresión_arit>
<expresión_arit> → (<expresión_arit> <operador_arit> <expresión_arit>) | <identificador> | <números> | <expresión_arit> <operador_arit> <expresión_arit>
<operador_arit> → + | * | - | /
```

---

## 2. PROBLEMAS IDENTIFICADOS

### 2.1 RECURSIÓN POR LA IZQUIERDA DIRECTA

#### **PROBLEMA #1: <expresión_arit>**
```
<expresión_arit> → (<expresión_arit> <operador_arit> <expresión_arit>) 
                  | <identificador> 
                  | <números> 
                  | <expresión_arit> <operador_arit> <expresión_arit>  ← RECURSIÓN POR LA IZQUIERDA
```

**¿Por qué es un problema?**
- La última alternativa comienza con `<expresión_arit>` (el lado izquierdo de la regla)
- Un analizador sintáctico descendente entraría en **bucle infinito** intentando parsear esto
- No puede decidir qué alternativa tomar sin lookahead infinito

**Tipo de recursión:** Directa (ocurre en la misma regla)

---

### 2.2 AMBIGÜEDADES

#### **PROBLEMA #2: <expresión_arit> - Falta de Precedencia de Operadores**
```
<expresión_arit> → (<expresión_arit> <operador_arit> <expresión_arit>) 
                  | <identificador> 
                  | <números> 
                  | <expresión_arit> <operador_arit> <expresión_arit>
```

**¿Por qué es ambigua?**

Ejemplo: `a + b * c`

Puede ser derivado de dos formas diferentes:

**Derivación 1:** `(a + b) * c` 
```
<expresión_arit>
  ├─ <expresión_arit> + <expresión_arit>
  │    ├─ a
  │    └─ b * c
```

**Derivación 2:** `a + (b * c)`
```
<expresión_arit>
  ├─ <expresión_arit> + <expresión_arit>
  │    ├─ a
  │    └─ b * c
```

**Resultado:** El árbol sintáctico es diferente → **¡AMBIGÜEDAD!**

**Causa:** No hay reglas que especifiquen la **precedencia de operadores** (`*` y `/` deben evaluarse antes que `+` y `-`)

---

## 3. CORRECCIÓN DE PROBLEMAS

### 3.1 ELIMINACIÓN DE RECURSIÓN POR LA IZQUIERDA EN <expresión_arit>

**Regla original con recursión por la izquierda:**
```
<expresión_arit> → <expresión_arit> <operador_arit> <expresión_arit> | ...
```

**Transformación:**

Usamos la técnica de **eliminación de recursión por la izquierda** mediante factorización:

Si tenemos: `A → A α | β`

Se transforma a:
```
A → β A'
A' → α A' | ε
```

**Aplicado a <expresión_arit>:**

Primero, reorganizamos para dejar claro qué alternativas son recursivas por la izquierda:

```
<expresión_arit> → <expresión_arit> <operador_arit> <expresión_arit>  [RECURSIVA IZQ]
                 | (<expresión_arit> <operador_arit> <expresión_arit>) [PUEDE SER RECURSIVA]
                 | <identificador>                                      [BASE]
                 | <números>                                            [BASE]
```

**Problema adicional:** La alternativa con paréntesis `(<expresión_arit> ...)` también es problemática porque después de `(` esperamos una expresión que puede empezar con `(`.

---

### 3.2 RESOLUCIÓN: INTRODUCIR PRECEDENCIA DE OPERADORES

Para eliminar tanto la recursión por la izquierda como la ambigüedad, usamos **reglas separadas para niveles de precedencia**:

```
<expresión_arit> → <término> <expr_arit'>
<expr_arit'> → (+ | -) <término> <expr_arit'> | ε

<término> → <factor> <término'>
<término'> → (* | /) <factor> <término'> | ε

<factor> → (<expresión_arit>) | <identificador> | <números>
```

**¿Cómo funciona?**

- **<expresión_arit>**: Maneja suma y resta (menor precedencia)
- **<término>**: Maneja multiplicación y división (mayor precedencia)
- **<factor>**: Maneja paréntesis e identificadores/números (operandos)

**Ejemplo: `a + b * c`**

```
<expresión_arit>
  ├─ <término>
  │   ├─ <factor> → a
  │   └─ <término'> → ε
  └─ <expr_arit'>
      ├─ +
      ├─ <término>
      │   ├─ <factor> → b
      │   └─ <término'>
      │       ├─ *
      │       ├─ <factor> → c
      │       └─ <término'> → ε
      └─ <expr_arit'> → ε
```

**Resultado:** `a + (b * c)` ✅ (correcto, respeta precedencia)

---

## 4. GRAMÁTICA CORREGIDA

```
<programa> → begin <declaraciones> <órdenes> end

<declaraciones> → <declaración> <declaraciones'> 
<declaraciones'> → ; <declaración> <declaraciones'> | ε

<declaración> → <tipo> <lista_variables>

<tipo> → entero | real

<lista_variables> → <identificador> <lista_variables'>
<lista_variables'> → , <identificador> <lista_variables'> | ε

<identificador> → <letra> <identificador'>
<identificador'> → <letraN> <identificador'> | ε

<letra> → A|B|C|...|Z|a|b|c|...|z

<letraN> → A|B|C|...|Z|a|b|c|...|z|0|1|...|9

<órdenes> → <orden> <órdenes'>
<órdenes'> → ; <orden> <órdenes'> | ε

<orden> → <condición> | <bucle_while> | <asignar>

<condición> → if (<comparación>) <órdenes> <condición'>
<condición'> → else <órdenes> end | end

<comparación> → <operador> <condición_op> <operador>

<condición_op> → = | <= | >= | ≠ | < | >

<operador> → <identificador> | <números>

<números> → <número_entero> <números'>
<números'> → . <número_entero> | ε

<número_entero> → <número> <número_entero'>
<número_entero'> → <número> <número_entero'> | ε

<número> → 0|1|2|3|4|5|6|7|8|9

<bucle_while> → while (<comparación>) <órdenes> endwhile

<asignar> → <identificador> := <expresión_arit>

<expresión_arit> → <término> <expr_arit'>
<expr_arit'> → (+ | -) <término> <expr_arit'> | ε

<término> → <factor> <término'>
<término'> → (* | /) <factor> <término'> | ε

<factor> → ( <expresión_arit> ) | <identificador> | <números>

<operador_arit> → + | * | - | /
```

---

## 5. RESUMEN DE CAMBIOS

| Regla | Problema | Solución |
|-------|----------|----------|
| `<declaraciones>` | Recursión derecha | Convertida a recursión derecha con regla auxiliar |
| `<lista_variables>` | Recursión derecha | Convertida a recursión derecha con regla auxiliar |
| `<identificador>` | Recursión derecha | Convertida a recursión derecha con regla auxiliar |
| `<resto_letras>` | Eliminada innecesaria | Fusionada en reglas auxiliares |
| `<órdenes>` | Recursión derecha | Convertida a recursión derecha con regla auxiliar |
| `<condición>` | Ambigua (if-else) | Resuelto con regla auxiliar <condición'> |
| `<número_entero>` | Recursión derecha | Convertida a recursión derecha con regla auxiliar |
| `<números>` | Recursión derecha | Convertida a recursión derecha con regla auxiliar |
| `<expresión_arit>` | **RECURSIÓN IZQUIERDA + AMBIGÜEDAD** | **Reescrita con precedencia de operadores** |

---

## 6. VENTAJAS DE LA GRAMÁTICA CORREGIDA

✅ **Sin recursión por la izquierda** → Compatible con analizadores descendentes  
✅ **Sin ambigüedades** → Árbol sintáctico único para cada programa  
✅ **Con precedencia de operadores** → `*` y `/` se evalúan antes que `+` y `-`  
✅ **Con asociatividad izquierda** → `a + b + c` = `(a + b) + c`  

---

## 7. VALIDACIÓN CON EJEMPLOS

**Ejemplo 1:** `a + b * c`
- **Resultado esperado:** `a + (b * c)` ✅
- **Gramática corregida lo produce correctamente**

**Ejemplo 2:** `(a + b) * c`
- **Resultado esperado:** `(a + b) * c` ✅
- **Los paréntesis fuerzan el orden**

**Ejemplo 3:** `a * b + c * d`
- **Resultado esperado:** `(a * b) + (c * d)` ✅
- **Multiplicaciones se evalúan primero**

---

## CONCLUSIÓN

La gramática original tenía **2 problemas principales**:

1. **Recursión por la izquierda en `<expresión_arit>`** → Imposible de parsear con descendentes
2. **Ambigüedad en precedencia de operadores** → Múltiples árboles sintácticos válidos

**Solución aplicada:**
- Reescribir `<expresión_arit>` con niveles de precedencia
- Convertir recursión derecha en reglas auxiliares con ε
- Resolver ambigüedad del if-else con regla auxiliar

**Resultado:** Gramática válida para analizador sintáctico descendente recursivo.
