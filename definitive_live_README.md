# 🐋 Definitive Live Whale Detector

## ¿Qué hace?

Monitorea **en tiempo real** un mercado de Polymarket y te alerta cuando aparece una "ballena" (trade grande). Corre continuamente hasta que lo detengas con `Ctrl+C`.

## 📊 Flujo de Trabajo

```
1. Ingresas URL del evento
   ↓
2. El script muestra todos los submercados disponibles
   ↓
3. Seleccionas el submercado que te interesa
   ↓
4. Defines el umbral de ballena (ej: $1000)
   ↓
5. El monitor inicia y corre en tiempo real
   ↓
6. Cada 10 segundos consulta nuevos trades
   ↓
7. Si detecta un trade ≥ umbral → ALERTA 🐋
   ↓
8. Guarda historial automáticamente cada 10 ciclos
   ↓
9. Presionas Ctrl+C para detener
   ↓
10. Guarda archivos finales con todo el log
```

## 🚀 Cómo Usar

```bash
python definitive_live.py
```

**Ejemplo de interacción:**

```
📎 Introduce la URL del evento de Polymarket: 
https://polymarket.com/event/will-the-us-invade-venezuela

[Muestra submercados numerados]

🎯 Selecciona el número del submercado (1-5): 2

💰 Ingresa el umbral mínimo en USD para detectar ballenas (ej: 1000): 2500

🚀 Iniciando monitor en tiempo real...
   Presiona Ctrl+C para detener
```

**Monitor corriendo:**

```
✅ [20:15:32] Ciclo #1 - Sin ballenas nuevas | Total: 0
✅ [20:15:42] Ciclo #2 - Sin ballenas nuevas | Total: 0

🐋🐋 BALLENA GRANDE DETECTADA 🐋🐋
💰 Valor: $5,432.50 USD
📊 Mercado: January 31
🎯 Outcome: Yes
📈 Lado: COMPRA
...

🎯 [20:16:12] 1 ballena(s) nueva(s)!
```

## ✨ Características

### Monitor en Tiempo Real
- Consulta nuevos trades cada **10 segundos**
- Filtra solo los que **no has visto antes**
- Detecta ballenas **instantáneamente**

### Sistema de Categorización
- 🐋🐋🐋 **≥ $10,000** - MEGA BALLENA
- 🐋🐋 **≥ $5,000** - BALLENA GRANDE
- 🐋 **≥ $2,000** - BALLENA
- 🦈 **< $2,000** - TIBURÓN (si cumple tu umbral)

### Gestión de Historial
- **Evita duplicados**: Solo alerta trades nuevos
- **Auto-guardado**: Cada 10 ciclos (~100 segundos)
- **Persistencia**: Si reinicias, carga trades ya vistos
- **Límite inteligente**: Mantiene máximo 1000 trades en memoria

### Alertas Completas
Cada ballena detectada muestra:
- 💰 Valor en USD
- 📊 Mercado y outcome
- 📈 Lado (COMPRA/VENTA)
- 💵 Precio y porcentaje
- 🕐 Timestamp
- 👤 Usuario y wallet
- 🔗 Links a perfil y transacción

## 📁 Archivos Generados

Todos los archivos se guardan en la carpeta `trades_live/`:

1. **`.json`** - Historial de trades vistos y ballenas detectadas
2. **`.txt`** - Log formateado con todas las ballenas completas

**Formato del nombre:**
```
slug-del-mercado_YYYYMMDD_HHMMSS.json
slug-del-mercado_YYYYMMDD_HHMMSS.txt
```

## 💡 Casos de Uso

### Vigilar Ballenas Grandes
```
Umbral: $5000
```
→ Solo alertas cuando alguien mueve > $5K

### Detectar Toda Actividad Grande
```
Umbral: $1000
```
→ Alertas de trades medianos-grandes

### Mega Ballenas Solamente
```
Umbral: $10000
```
→ Solo movimientos masivos

## 🎮 Control del Monitor

### Iniciar
```bash
python definitive_live.py
```

### Detener
```
Presiona Ctrl+C
```

El script:
1. Detecta la señal
2. Guarda todo el historial
3. Muestra rutas de archivos
4. Sale limpiamente

### Reiniciar
Si reinicias el script:
- ✅ Carga trades ya vistos (evita duplicados)
- ✅ Continúa el contador de ballenas
- ✅ Agrega nuevas alertas al log existente

## 📌 Notas Importantes

- **Intervalo**: 10 segundos entre consultas (configurable en código)
- **Límite por consulta**: Obtiene últimos 50 trades cada vez
- **Sin duplicados**: Sistema inteligente de IDs únicos
- **Auto-guardado**: No pierdes datos si se cae
- **Ctrl+C seguro**: Siempre guarda antes de salir

## 🆚 vs definitive_trade.py

| Aspecto | definitive_live.py | definitive_trade.py |
|---------|-------------------|---------------------|
| **Tipo** | Monitor en tiempo real | Análisis histórico |
| **Cuándo usar** | Ver el presente | Ver el pasado |
| **Datos** | Trades nuevos en vivo | Trades pasados |
| **Duración** | Corre continuamente | Se ejecuta una vez |
| **Output** | Alertas dinámicas | Reporte estático |
| **Uso** | Vigilancia activa | Investigación |

## 🔧 Configuración Avanzada

Para modificar el intervalo de consultas, edita la línea 18 del script:

```python
INTERVALO_POLLING = 10  # Cambia a 5, 15, 30, etc.
```

Valores recomendados:
- **5 segundos**: Mercados muy activos
- **10 segundos**: Balance ideal (default)
- **30 segundos**: Mercados tranquilos
- **60 segundos**: Solo grandes movimientos

## 💪 Ventajas

✅ No te pierdes ninguna ballena  
✅ Alertas instantáneas  
✅ Historial completo guardado  
✅ Información detallada de cada trade  
✅ Links directos a perfil y transacción  
✅ Sin duplicados ni falsos positivos  
✅ Gestión segura de memoria
