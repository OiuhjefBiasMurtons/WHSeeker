# Guía de Uso - Trades Scripts

## 📊 trades.py - Analizador de Trades

Analiza los trades más grandes de un mercado de Polymarket.

### Uso Básico

```bash
# Usar con el slug por defecto
python trades.py

# Especificar un slug diferente
python trades.py --slug "will-trump-win-2024"

# Personalizar límite de trades y top a mostrar
python trades.py --slug "will-trump-win-2024" --limit 200 --top 30
```

### Argumentos Disponibles

- `--slug`: Slug del mercado a analizar (default: `will-the-us-invade-venezuela-by-january-31-2026`)
- `--limit`: Número máximo de trades a obtener (default: `100`)
- `--top`: Número de top trades a mostrar (default: `20`)

### Ejemplos

```bash
# Analizar un mercado específico con más trades
python trades.py --slug "bitcoin-above-100k-by-2025" --limit 500

# Ver solo los top 10 trades más grandes
python trades.py --slug "will-trump-win-2024" --top 10

# Combinación completa
python trades.py --slug "ethereum-price-prediction" --limit 300 --top 25
```

---

## 🐋 trades_live.py - Detector de Ballenas en Tiempo Real

Monitorea en tiempo real los trades grandes (ballenas) de un mercado.

### Uso Básico

```bash
# Usar con el slug por defecto
python trades_live.py

# Especificar un slug diferente
python trades_live.py --slug "will-trump-win-2024"

# Usar un condition_id específico (más preciso)
python trades_live.py --condition-id "0x1234567890abcdef..."
```

### Argumentos Disponibles

- `--slug`: Slug del mercado a monitorear (default: `will-the-us-invade-venezuela-by-january-31-2026`)
- `--condition-id`: Condition ID del mercado (si se especifica, se usa en lugar del slug)
- `--umbral`: Umbral mínimo en USD para detectar ballenas (default: `1000`)
- `--intervalo`: Intervalo en segundos entre verificaciones (default: `10`)

### Ejemplos

```bash
# Monitorear con umbral más alto (solo ballenas grandes)
python trades_live.py --slug "bitcoin-above-100k-by-2025" --umbral 5000

# Verificar más frecuentemente (cada 5 segundos)
python trades_live.py --slug "will-trump-win-2024" --intervalo 5

# Usar condition_id específico con umbral personalizado
python trades_live.py --condition-id "0xabc123..." --umbral 2000 --intervalo 15

# Monitorear ballenas pequeñas con verificación rápida
python trades_live.py --slug "ethereum-price" --umbral 500 --intervalo 5
```

### Detener el Monitor

Presiona `Ctrl+C` para detener el monitor de forma segura. El historial se guardará automáticamente.

---

## 💡 Consejos

1. **Encontrar el slug**: El slug es la parte final de la URL del mercado en Polymarket
   - Ejemplo: `https://polymarket.com/event/will-trump-win-2024` → slug: `will-trump-win-2024`

2. **Usar condition_id**: Para mercados con múltiples outcomes, es mejor usar el `condition_id` específico
   - Puedes obtenerlo ejecutando primero `trades.py` con el slug

3. **Ajustar el umbral**: 
   - `$1000+` → Ballenas normales
   - `$5000+` → Ballenas grandes
   - `$10000+` → Mega ballenas

4. **Intervalo de polling**:
   - Mercados activos: `5-10 segundos`
   - Mercados menos activos: `15-30 segundos`
   - No usar menos de 5 segundos para evitar rate limiting

---

## 📝 Notas

### Archivos Generados

Ambos scripts generan **dos tipos de archivos** por cada ejecución:

#### **trades.py**
Guarda los archivos en la carpeta `trades/`:
- **JSON** (`{slug}_{timestamp}.json`): Datos crudos de la API
- **TXT** (`{slug}_{timestamp}.txt`): Reporte formateado y legible

**Ejemplo:**
```
trades/will-the-us-invade-venezuela-by-january-31-2026_20260104_194322.json
trades/will-the-us-invade-venezuela-by-january-31-2026_20260104_194322.txt
```

**Contenido del archivo .txt:**
- Información del mercado
- Top N trades más grandes (formateado)
- **Información del usuario** para cada trade:
  - Nombre de usuario o pseudónimo
  - Dirección de wallet (Polygon)
  - URL del perfil en Polymarket
  - Hash de la transacción (con link a Polygonscan)
- Estadísticas completas
- Fecha y hora del análisis

#### **trades_live.py**
Guarda los archivos en la carpeta `trades_live/`:
- **JSON** (`{slug}_{timestamp}.json`): Historial de trades vistos
- **TXT** (`{slug}_{timestamp}.txt`): Log de ballenas detectadas

**Ejemplo:**
```
trades_live/will-trump-win-2024_20260104_143025.json
trades_live/will-trump-win-2024_20260104_143025.txt
```

**Contenido del archivo .txt:**
- Información del mercado y configuración
- Total de ballenas detectadas
- Log completo de cada ballena detectada con:
  - Valor, mercado, outcome, lado, precio y hora
  - **Información del usuario**: nombre, wallet, perfil de Polymarket
  - **Hash de transacción** con link a Polygonscan
- Última actualización

### Estructura de Carpetas

```
gravity/
├── trades/              # Archivos generados por trades.py
│   ├── slug1_20260104_120000.json  # Datos JSON
│   ├── slug1_20260104_120000.txt   # Reporte formateado
│   ├── slug2_20260104_130000.json
│   └── slug2_20260104_130000.txt
├── trades_live/         # Archivos generados por trades_live.py
│   ├── slug1_20260104_140000.json  # Historial JSON
│   ├── slug1_20260104_140000.txt   # Log de ballenas
│   ├── slug2_20260104_150000.json
│   └── slug2_20260104_150000.txt
├── trades.py
└── trades_live.py
```

### Ventajas de los Archivos .txt

✅ **Fácil lectura**: Formato amigable para revisión manual  
✅ **Compartible**: Puedes compartir el reporte sin necesidad de procesar JSON  
✅ **Histórico**: Mantiene un registro legible de todas las ejecuciones  
✅ **Emojis y formato**: Conserva toda la presentación visual de la terminal  

### Otros Detalles

- Las carpetas se crean automáticamente si no existen
- Los timestamps están en formato `YYYYMMDD_HHMMSS`
- Los scripts requieren las variables de entorno configuradas en `.env`
- Cada ejecución genera archivos nuevos (no sobrescribe archivos anteriores)
- Los archivos .txt usan codificación UTF-8 para soportar emojis
