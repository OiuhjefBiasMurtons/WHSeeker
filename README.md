# 🐋 WahleWatcher - Polymarket Whale Detector

Sistema completo para detectar y analizar "ballenas" (trades grandes) en mercados de Polymarket.

## 🚀 Scripts Principales

### 1. [definitive_live.py](definitive_live_README.md) 📡
**Monitor en tiempo real** de ballenas. Detecta trades grandes mientras suceden.

```bash
python definitive_live.py
```

### 2. [definitive_trade.py](definitive_trade_README.md) 📊
**Análisis histórico** de trades. Examina los trades más grandes del pasado.

```bash
python definitive_trade.py
```

## ⚙️ Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/WahleWatcher.git
cd WahleWatcher
```

### 2. Instalar dependencias
```bash
pip install requests python-dotenv
```

### 3. Configurar variables de entorno (opcional)
Crea un archivo `.env` si necesitas credenciales específicas:
```bash
# .env
POLYMARKET_API_KEY=tu_api_key_si_es_necesario
```

## 📖 Documentación Completa

- **[Definitive Live README](definitive_live_README.md)** - Guía completa del monitor en tiempo real
- **[Definitive Trade README](definitive_trade_README.md)** - Guía completa del analizador histórico

## 🎯 Características

- ✅ Selección interactiva de submercados
- ✅ Paginación automática (obtén miles de trades)
- ✅ Categorización de ballenas por tamaño
- ✅ Información completa de usuarios y transacciones
- ✅ Generación de reportes en JSON y TXT
- ✅ Sistema anti-duplicados
- ✅ Auto-guardado de historial

## 📊 Estructura del Proyecto

```
gravity/
├── definitive_live.py          # Monitor en tiempo real
├── definitive_trade.py         # Analizador histórico
├── definitive_live_README.md   # Docs del monitor
├── definitive_trade_README.md  # Docs del analizador
├── trades/                     # Análisis históricos
└── trades_live/                # Logs del monitor
```

## 💡 Casos de Uso

### Ver Ballenas en Vivo
```bash
python definitive_live.py
# Umbral recomendado: $1000-$5000
```

### Analizar Historia de un Mercado
```bash
python definitive_trade.py
# Trades recomendados: 1000-5000
```

## 🐋 Categorías de Ballenas

| Categoría | Valor | Emoji |
|-----------|-------|-------|
| Mega Ballena | ≥ $10,000 | 🐋🐋🐋 |
| Ballena Grande | ≥ $5,000 | 🐋🐋 |
| Ballena | ≥ $2,000 | 🐋 |
| Tiburón | ≥ $1,000 | 🦈 |

## 🔗 APIs Utilizadas

- **Gamma API**: Información de mercados y eventos
- **Data API**: Trades e información de trading

## 📝 Licencia

MIT

## 👤 Autor

Desarrollado para análisis de mercados de Polymarket.

## 🙏 Contribuciones

Las contribuciones son bienvenidas! Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request
