# 🐋 Definitive Trade Analyzer

## ¿Qué hace?

Analiza los trades **históricos** más grandes de un mercado de Polymarket. Te permite ver quiénes fueron las "ballenas" que movieron más dinero en el pasado.

## 📊 Flujo de Trabajo

```
1. Ingresas URL del evento
   ↓
2. El script muestra todos los submercados disponibles
   ↓
3. Seleccionas el submercado que te interesa
   ↓
4. Defines cuántos trades quieres analizar (ej: 5000)
   ↓
5. Defines cuántos top trades quieres ver (ej: 20)
   ↓
6. El script obtiene los trades (con paginación automática)
   ↓
7. Analiza y ordena por tamaño
   ↓
8. Muestra el TOP N de ballenas más grandes
   ↓
9. Genera estadísticas del mercado
   ↓
10. Guarda resultados en archivos JSON y TXT
```

## 🚀 Cómo Usar

```bash
python definitive_trade.py
```

**Ejemplo de interacción:**

```
📎 Introduce la URL del evento de Polymarket: 
https://polymarket.com/event/will-the-us-invade-venezuela

[Muestra submercados numerados]

🎯 Selecciona el número del submercado (1-5): 2

📊 ¿Cuántos trades quieres obtener? (default: 100): 5000

🏆 ¿Cuántos top trades quieres ver? (default: 20): 30
```

## ✨ Características

### Paginación Automática
- Si solicitas > 500 trades, hace múltiples peticiones automáticamente
- Ejemplo: 5000 trades = 10 peticiones de 500 cada una
- Pausa de 0.5s entre peticiones para no saturar la API

### Análisis Completo
- **Top Trades**: Muestra los N trades más grandes ordenados por valor
- **Información de Usuario**: Nombre, wallet, perfil, transaction hash
- **Estadísticas**: Volumen total, promedio, máximo, mínimo, distribución BUY/SELL

### Categorización Visual
- 🐋 **≥ $10,000** - Ballena grande
- 🦈 **≥ $5,000** - Tiburón
- 🐟 **≥ $1,000** - Pez grande
- 🐠 **< $1,000** - Pez normal

## 📁 Archivos Generados

Todos los archivos se guardan en la carpeta `trades/`:

1. **`.json`** - Datos crudos de todos los trades
2. **`.txt`** - Reporte formateado con:
   - Top N trades más grandes
   - Información detallada de cada trade
   - Estadísticas completas del mercado

**Formato del nombre:**
```
slug-del-mercado_YYYYMMDD_HHMMSS.json
slug-del-mercado_YYYYMMDD_HHMMSS.txt
```

## 💡 Casos de Uso

### Ver Historia de un Mercado
```
Trades: 5000
Top: 50
```
→ Obtienes los 50 trades más grandes de los últimos 5000

### Análisis Rápido Reciente
```
Trades: 100
Top: 10
```
→ Los 10 trades más grandes de los últimos 100

### Análisis Profundo Completo
```
Trades: 10000
Top: 100
```
→ Los 100 trades más grandes de la historia del mercado

## 📌 Notas Importantes

- **Límite de API**: La API devuelve máximo 500 trades por petición
- **Trades Recientes Primero**: La API ordena por más recientes
- **Más Trades = Más Historia**: Solicita más trades para ver días/semanas anteriores
- **Paginación Transparente**: Si pides 5000, el script hace 10 peticiones automáticamente

## 🆚 vs definitive_live.py

| Aspecto | definitive_trade.py | definitive_live.py |
|---------|---------------------|-------------------|
| **Tipo** | Análisis histórico | Monitor en tiempo real |
| **Cuándo usar** | Ver el pasado | Ver el presente |
| **Datos** | Trades pasados | Trades nuevos en vivo |
| **Duración** | Se ejecuta una vez | Corre continuamente |
| **Output** | Reporte estático | Alertas dinámicas |
