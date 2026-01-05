# 📚 Guía de Funcionamiento: new_try.py

## 🎯 ¿Qué hace este programa?

Este programa obtiene información de un mercado de Polymarket (una plataforma de apuestas de predicción) de manera simple y paso a paso. Es el primer paso para construir un detector de "ballenas" (grandes transacciones).

---

## 🏗️ Estructura del Programa

### 1. **Importaciones y Configuración**

```python
import requests      # Para hacer peticiones HTTP a la API
import json         # Para trabajar con datos JSON
from dotenv import load_dotenv  # Para cargar variables de entorno
import os           # Para acceder a variables de entorno
```

**URLs de las APIs de Polymarket:**
- `GAMMA_API`: API principal para información de mercados
- `DATA_API`: API para datos históricos y trades
- `CLOB_API`: API del libro de órdenes (Central Limit Order Book)

---

## 📖 Paso a Paso: ¿Cómo Funciona?

### **PASO 1: Obtener Información del Mercado**

#### 🔍 ¿Qué hace?

Busca información sobre un mercado específico de Polymarket usando su "slug" (identificador en la URL).

#### 📝 Ejemplo:

Si la URL del mercado es:
```
https://polymarket.com/event/will-the-us-invade-venezuela-in-2025
```

El **slug** es: `will-the-us-invade-venezuela-in-2025`

#### 🔧 ¿Cómo lo hace?

1. **Hace una petición GET** a la API de Gamma:
   ```
   GET https://gamma-api.polymarket.com/markets?slug=will-the-us-invade-venezuela-in-2025
   ```

2. **Recibe una respuesta JSON** con toda la información del mercado

3. **Guarda la respuesta** en `market_response.json` para poder inspeccionarla

4. **Extrae y muestra** la información importante

---

## 📊 ¿Qué Información Obtiene?

### **A. Información del Mercado Individual**

Esto es un mercado específico dentro del evento (por ejemplo, "¿Pasará antes del 31 de diciembre?"):

- **Pregunta**: La pregunta del mercado
- **Condition ID**: Identificador único del mercado (formato hexadecimal)
- **Slug**: Identificador amigable para URLs
- **Volumen Total**: Cuánto dinero se ha apostado en total
- **Activo**: Si el mercado está activo
- **Cerrado**: Si el mercado ya se resolvió

**Ejemplo de salida:**
```
📊 INFORMACIÓN DEL MERCADO INDIVIDUAL:
   Pregunta: Will the U.S. invade Venezuela by December 31, 2025?
   Condition ID: 0x62f31557b0e55475789b57a94ac385ee438ef9f800117fd1b823a0797b1fdd68
   Slug: will-the-us-invade-venezuela-in-2025
   Volumen Total: $2,764,332.08
   Activo: True
   Cerrado: True
```

### **B. Información del Evento (Más Importante)**

Un evento puede tener **múltiples mercados** con diferentes fechas límite. Esta información muestra el evento completo:

- **Título**: Título del evento
- **Volumen 24h**: Dinero apostado en las últimas 24 horas
- **Volumen Total**: Dinero total apostado en el evento
- **Activo**: Si el evento sigue activo
- **Cerrado**: Si el evento terminó
- **Liquidez**: Dinero disponible para hacer trades

**Ejemplo de salida:**
```
🎪 INFORMACIÓN DEL EVENTO (ACTIVO):
   Título: Will the U.S. invade Venezuela by...?
   Volumen 24h: $3,338,418.87  ← ¡Mucha actividad!
   Volumen Total: $9,375,085.79
   Activo: True
   Cerrado: False  ← ¡Sigue activo!
   Liquidez: $414,432.17
```

### **C. CLOB Token IDs**

Estos son identificadores únicos para los "tokens" del mercado (generalmente YES/NO):

```
🔑 CLOB Token IDs:
   1. 28510305071001528588232263061858620884071686412926518442255373887747921822222
   2. 81046748927736052916392088237473207584765682653658270710464996485326088705956
```

**¿Para qué sirven?**
- Necesarios para obtener trades específicos
- Representan los dos outcomes posibles (YES/NO)

---

## 🔑 Conceptos Clave

### **Mercado vs Evento**

- **Mercado Individual**: Una pregunta específica con una fecha límite
  - Ejemplo: "¿Pasará antes del 31 de diciembre de 2025?"
  - Puede estar cerrado si ya pasó la fecha

- **Evento**: Agrupa varios mercados relacionados
  - Ejemplo: "¿Invadirá EE.UU. Venezuela?"
  - Puede tener mercados con diferentes fechas límite
  - El evento sigue activo mientras haya mercados abiertos

### **¿Por qué es importante esta distinción?**

En el ejemplo de Venezuela:
- El mercado de "31 de diciembre" está **cerrado** (la fecha ya pasó)
- Pero el **evento** sigue **activo** con $3.3M de volumen en 24h
- Hay otros mercados en el evento que siguen abiertos

---

## 🚀 ¿Cómo Ejecutar el Programa?

```bash
cd gravity
python new_try.py
```

---

## 📁 Archivos Generados

### `market_response.json`

Contiene la respuesta completa de la API en formato JSON. Útil para:
- Inspeccionar todos los datos disponibles
- Debugging
- Entender la estructura de la API

---

## 🎯 Próximos Pasos

Este es solo el **Paso 1** de un detector de ballenas completo. Los siguientes pasos serían:

1. ✅ **PASO 1**: Obtener información del mercado (COMPLETADO)
2. 🔜 **PASO 2**: Obtener trades del mercado
3. 🔜 **PASO 3**: Filtrar trades grandes (ballenas)
4. 🔜 **PASO 4**: Monitorear en tiempo real

---

## 💡 Ejemplo de Uso Real

```python
# El programa busca este mercado:
slug = "will-the-us-invade-venezuela-in-2025"

# Hace esta petición:
GET https://gamma-api.polymarket.com/markets?slug=will-the-us-invade-venezuela-in-2025

# Obtiene datos como:
{
  "question": "Will the U.S. invade Venezuela by December 31, 2025?",
  "conditionId": "0x62f31...",
  "events": [{
    "volume24hr": 3338418.87,  # $3.3M en 24 horas!
    "active": true,
    "closed": false
  }]
}
```

---

## ❓ Preguntas Frecuentes

### ¿Por qué el mercado muestra "Cerrado: True" pero el evento "Cerrado: False"?

Porque el mercado específico de "31 de diciembre" ya pasó y se resolvió, pero el evento completo tiene otros mercados que siguen abiertos.

### ¿Qué es un Condition ID?

Es un identificador único en formato hexadecimal que Polymarket usa internamente para identificar cada mercado. Es como un "número de serie" del mercado.

### ¿Para qué sirven los CLOB Token IDs?

Son necesarios para:
- Obtener el libro de órdenes (orderbook)
- Consultar trades específicos
- Hacer operaciones en el mercado

---

## 🔍 Debugging

Si algo falla, revisa:

1. **Conexión a internet**: El programa necesita acceso a las APIs de Polymarket
2. **Slug correcto**: Verifica que el slug coincida con la URL del mercado
3. **market_response.json**: Revisa este archivo para ver qué datos llegaron
4. **Status Code**: Si no es 200, hay un error en la petición

---

## 📚 Recursos

- [Polymarket](https://polymarket.com)
- [Documentación API Gamma](https://docs.polymarket.com)
- Archivo de respuesta: `market_response.json`
