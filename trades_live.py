#!/usr/bin/env python3
"""
Polymarket Live Whale Detector - Configurable
Monitor en tiempo real de ballenas con selección de mercado
"""

import requests
import json
import time
import signal
import sys
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
import argparse

load_dotenv()

# URLs de API
GAMMA_API = "https://gamma-api.polymarket.com"
DATA_API = "https://data-api.polymarket.com"

# ============================================================================
# CONFIGURACIÓN - CAMBIA ESTOS VALORES
# ============================================================================

# OPCIÓN 1: Usar slug (busca el mercado por su URL)
USE_SLUG = True
MARKET_SLUG = "will-the-us-invade-venezuela-by-january-31-2026"

# OPCIÓN 2: Usar condition_id directamente (más preciso)
# Si quieres monitorear un mercado específico (ej: January 31),
# pon USE_SLUG = False y especifica el condition_id aquí
USE_CONDITION_ID = False
CONDITION_ID = "0x..."  # Reemplaza con el condition_id del mercado que quieres

# Configuración de detección
UMBRAL_BALLENA_USD = 1000  # Trades >= $1000 son "ballenas"
INTERVALO_POLLING = 10  # Segundos entre verificaciones

# ============================================================================

class WhaleDetector:
    """Detector de ballenas en tiempo real"""
    
    def __init__(self, condition_id=None, slug=None, umbral=1000):
        self.condition_id = condition_id
        self.slug = slug
        self.umbral = umbral
        self.trades_vistos = set()
        self.ballenas_detectadas = 0
        self.running = True
        self.market_info = None
        self.log_ballenas = []  # Para guardar el log formateado
        
        # Crear carpeta trades_live si no existe
        trades_live_dir = Path("trades_live")
        trades_live_dir.mkdir(exist_ok=True)
        
        # Generar nombre de archivo dinámico con slug/condition_id y timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = slug if slug else (condition_id[:20] if condition_id else "unknown")
        # Limpiar el nombre para que sea válido como nombre de archivo
        base_name = base_name.replace("/", "-").replace(":", "-")
        filename = f"{base_name}_{timestamp}.json"
        self.historial_path = trades_live_dir / filename
        self.txt_path = trades_live_dir / filename.replace('.json', '.txt')
        
        self.cargar_historial()
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, sig, frame):
        print("\n\n👋 Deteniendo monitor...")
        self.running = False
        self.guardar_historial()
        print(f"💾 Archivos guardados:")
        print(f"   - {self.historial_path} (datos JSON)")
        print(f"   - {self.txt_path} (log formateado)")
        print("¡Hasta luego!")
        sys.exit(0)
    
    def cargar_historial(self):
        if self.historial_path.exists():
            try:
                with open(self.historial_path, 'r') as f:
                    data = json.load(f)
                    self.trades_vistos = set(data.get('trades_vistos', []))
                    self.ballenas_detectadas = data.get('ballenas_detectadas', 0)
                print(f"📂 Historial cargado: {len(self.trades_vistos)} trades previos")
            except Exception as e:
                print(f"⚠️  No se pudo cargar historial: {e}")
    
    def guardar_historial(self):
        try:
            if len(self.trades_vistos) > 1000:
                self.trades_vistos = set(list(self.trades_vistos)[-500:])
            
            # Guardar JSON
            with open(self.historial_path, 'w') as f:
                json.dump({
                    'trades_vistos': list(self.trades_vistos),
                    'ballenas_detectadas': self.ballenas_detectadas,
                    'ultima_actualizacion': datetime.now().isoformat(),
                    'condition_id': self.condition_id,
                    'slug': self.slug
                }, f, indent=2)
            
            # Guardar log formateado en .txt
            with open(self.txt_path, 'w', encoding='utf-8') as f:
                f.write("🐋 POLYMARKET LIVE WHALE DETECTOR - LOG\n")
                f.write("="*80 + "\n\n")
                f.write(f"Mercado: {self.slug or self.condition_id}\n")
                if self.market_info:
                    f.write(f"Pregunta: {self.market_info.get('question', 'N/A')}\n")
                f.write(f"Umbral: ${self.umbral:,.2f} USD\n")
                f.write(f"Total de ballenas detectadas: {self.ballenas_detectadas}\n")
                f.write(f"Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("\n" + "="*80 + "\n\n")
                
                if self.log_ballenas:
                    f.write("BALLENAS DETECTADAS:\n\n")
                    f.write("\n".join(self.log_ballenas))
                else:
                    f.write("No se detectaron ballenas aún.\n")
                    
        except Exception as e:
            print(f"⚠️  Error al guardar historial: {e}")
    
    def obtener_info_mercado_por_slug(self):
        try:
            url = f"{GAMMA_API}/markets"
            params = {"slug": self.slug}
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    return data[0]
                elif isinstance(data, dict):
                    return data
            return None
        except Exception as e:
            print(f"❌ Error al obtener mercado: {e}")
            return None
    
    def obtener_trades_recientes(self, limit=50):
        try:
            url = f"{DATA_API}/trades"
            params = {
                "market": self.condition_id,
                "limit": limit
            }
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"⚠️  Error al obtener trades: {e}")
            return []
    
    def calcular_valor_trade(self, trade):
        try:
            return float(trade.get('size', 0))
        except (ValueError, TypeError):
            return 0.0
    
    def mostrar_ballena(self, trade, valor):
        side = trade.get('side', 'N/A').upper()
        price = float(trade.get('price', 0))
        outcome = trade.get('outcome', 'N/A')
        
        ts = trade.get('timestamp', trade.get('createdAt', 'N/A'))
        if isinstance(ts, str):
            try:
                dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                timestamp_str = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                timestamp_str = ts
        else:
            try:
                dt = datetime.fromtimestamp(float(ts))
                timestamp_str = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                timestamp_str = str(ts)
        
        if valor >= 10000:
            emoji = "🐋🐋🐋"
            categoria = "MEGA BALLENA"
        elif valor >= 5000:
            emoji = "🐋🐋"
            categoria = "BALLENA GRANDE"
        elif valor >= 2000:
            emoji = "🐋"
            categoria = "BALLENA"
        else:
            emoji = "🦈"
            categoria = "TIBURÓN"
        
        # Información del usuario
        wallet = trade.get('proxyWallet', 'N/A')
        username = trade.get('name', '')
        pseudonym = trade.get('pseudonym', '')
        tx_hash = trade.get('transactionHash', 'N/A')
        
        # Determinar el nombre a mostrar
        if username and username != '':
            display_name = username
        elif pseudonym and pseudonym != '':
            display_name = pseudonym
        else:
            display_name = 'Anónimo'
        
        # URL del perfil en Polymarket (basado en el wallet)
        profile_url = f"https://polymarket.com/profile/{wallet}" if wallet != 'N/A' else 'N/A'
        
        # URL de la transacción en Polygonscan
        tx_url = f"https://polygonscan.com/tx/{tx_hash}" if tx_hash != 'N/A' else 'N/A'
        
        mensaje = f"""
{'='*80}
{emoji} {categoria} DETECTADA {emoji}
{'='*80}
💰 Valor: ${valor:,.2f} USD
📊 Mercado: {self.market_info.get('question', 'N/A')[:60]}...
🎯 Outcome: {outcome}
📈 Lado: {'COMPRA' if side == 'BUY' else 'VENTA'}
💵 Precio: {price:.4f} ({price*100:.2f}%)
🕐 Hora: {timestamp_str}

👤 INFORMACIÓN DEL USUARIO:
   Nombre: {display_name}
   Wallet: {wallet}
   Perfil: {profile_url}
   TX Hash: {tx_hash[:20]}...{tx_hash[-10:] if len(tx_hash) > 30 else tx_hash}
   TX URL: {tx_url}
{'='*80}
"""
        print(mensaje)
        
        # Agregar al log
        self.log_ballenas.append(mensaje)
    
    def procesar_trades(self, trades):
        ballenas_nuevas = 0
        
        for trade in trades:
            trade_id = f"{trade.get('timestamp', '')}_{trade.get('side', '')}_{trade.get('size', '')}"
            
            if trade_id in self.trades_vistos:
                continue
            
            valor = self.calcular_valor_trade(trade)
            
            if valor >= self.umbral:
                self.mostrar_ballena(trade, valor)
                ballenas_nuevas += 1
                self.ballenas_detectadas += 1
            
            self.trades_vistos.add(trade_id)
        
        return ballenas_nuevas
    
    def ejecutar(self):
        print("\n" + "="*80)
        print("🐋 POLYMARKET LIVE WHALE DETECTOR")
        print("="*80)
        
        # Obtener condition_id si usamos slug
        if self.slug and not self.condition_id:
            print(f"\n📊 Buscando mercado: {self.slug}")
            self.market_info = self.obtener_info_mercado_por_slug()
            
            if not self.market_info:
                print("❌ No se pudo obtener información del mercado")
                return
            
            self.condition_id = self.market_info.get('conditionId')
            if not self.condition_id:
                print("❌ No se encontró condition_id")
                return
        
        print(f"\n💵 Umbral de ballena: ${self.umbral:,.2f} USD")
        print(f"⏱️  Intervalo de verificación: {INTERVALO_POLLING} segundos")
        print(f"🔑 Condition ID: {self.condition_id[:20]}...")
        
        # Mostrar info del mercado
        if self.market_info:
            events = self.market_info.get('events', [])
            if events:
                event = events[0]
                print(f"\n✅ Mercado encontrado:")
                print(f"   Pregunta: {self.market_info.get('question', 'N/A')}")
                print(f"   Volumen 24h: ${event.get('volume24hr', 0):,.2f}")
        
        print(f"\n🚀 Iniciando monitor en tiempo real...")
        print(f"   Presiona Ctrl+C para detener")
        print("="*80 + "\n")
        
        ciclo = 0
        
        try:
            while self.running:
                ciclo += 1
                hora_actual = datetime.now().strftime('%H:%M:%S')
                
                trades = self.obtener_trades_recientes(limit=50)
                
                if trades:
                    ballenas_nuevas = self.procesar_trades(trades)
                    
                    if ballenas_nuevas == 0 and ciclo % 5 == 0:
                        print(f"✅ [{hora_actual}] Ciclo #{ciclo} - Sin ballenas nuevas | Total: {self.ballenas_detectadas}")
                    elif ballenas_nuevas > 0:
                        print(f"🎯 [{hora_actual}] {ballenas_nuevas} ballena(s) nueva(s)!")
                else:
                    if ciclo % 5 == 0:
                        print(f"⚠️  [{hora_actual}] Ciclo #{ciclo} - No se pudieron obtener trades")
                
                if ciclo % 10 == 0:
                    self.guardar_historial()
                
                time.sleep(INTERVALO_POLLING)
                
        except KeyboardInterrupt:
            print("\n\n👋 Deteniendo monitor...")
            self.guardar_historial()
            print(f"💾 Archivos guardados:")
            print(f"   - {self.historial_path} (datos JSON)")
            print(f"   - {self.txt_path} (log formateado)")
            print("¡Hasta luego!")


def main():
    # Configurar parser de argumentos
    parser = argparse.ArgumentParser(
        description='Polymarket Live Whale Detector - Monitor en tiempo real de ballenas'
    )
    parser.add_argument(
        '--slug',
        type=str,
        default='will-the-us-invade-venezuela-by-january-31-2026',
        help='Slug del mercado a monitorear (ej: will-the-us-invade-venezuela-by-january-31-2026)'
    )
    parser.add_argument(
        '--condition-id',
        type=str,
        default=None,
        help='Condition ID del mercado (si se especifica, se usa en lugar del slug)'
    )
    parser.add_argument(
        '--umbral',
        type=float,
        default=1000,
        help='Umbral mínimo en USD para detectar ballenas (default: 1000)'
    )
    parser.add_argument(
        '--intervalo',
        type=int,
        default=10,
        help='Intervalo en segundos entre verificaciones (default: 10)'
    )
    
    args = parser.parse_args()
    
    # Actualizar intervalo global si se especificó
    global INTERVALO_POLLING
    INTERVALO_POLLING = args.intervalo
    
    print("\n💡 CONFIGURACIÓN:")
    print("="*80)
    
    if args.condition_id:
        print(f"🔑 Modo: Usar CONDITION_ID directo")
        print(f"   Condition ID: {args.condition_id[:20]}...")
        
        detector = WhaleDetector(
            condition_id=args.condition_id,
            umbral=args.umbral
        )
    else:
        print(f"📊 Modo: Buscar por SLUG")
        print(f"   Slug: {args.slug}")
        print(f"\n⚠️  NOTA: El slug solo encuentra UN mercado del evento.")
        print(f"   Si quieres monitorear un mercado específico,")
        print(f"   usa --condition-id en lugar de --slug")
        
        detector = WhaleDetector(
            slug=args.slug,
            umbral=args.umbral
        )
    
    print(f"💰 Umbral: ${args.umbral:,.2f} USD")
    print(f"⏱️  Intervalo: {args.intervalo} segundos")
    print("="*80)
    
    detector.ejecutar()


if __name__ == "__main__":
    main()
