#!/usr/bin/env python3
"""
Polymarket Definitive Live Whale Detector
Monitor en tiempo real de ballenas con selección interactiva de submercados
"""

import requests
import json
import time
import signal
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv()

# URLs de API
GAMMA_API = "https://gamma-api.polymarket.com"
DATA_API = "https://data-api.polymarket.com"

# Configuración de detección
INTERVALO_POLLING = 10  # Segundos entre verificaciones


class WhaleDetector:
    """Detector de ballenas en tiempo real"""
    
    def __init__(self, condition_id, slug, market_name, umbral):
        self.condition_id = condition_id
        self.slug = slug
        self.market_name = market_name
        self.umbral = umbral
        self.trades_vistos = set()
        self.ballenas_detectadas = 0
        self.running = True
        self.market_info = None
        self.log_ballenas = []
        
        # Crear carpeta trades_live si no existe
        trades_live_dir = Path("trades_live")
        trades_live_dir.mkdir(exist_ok=True)
        
        # Generar nombre de archivo dinámico con slug y timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = slug.replace("/", "-").replace(":", "-")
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
                    'slug': self.slug,
                    'market_name': self.market_name
                }, f, indent=2)
            
            # Guardar log formateado en .txt
            with open(self.txt_path, 'w', encoding='utf-8') as f:
                f.write("🐋 POLYMARKET DEFINITIVE LIVE WHALE DETECTOR - LOG\n")
                f.write("="*80 + "\n\n")
                f.write(f"Mercado: {self.market_name}\n")
                f.write(f"Slug: {self.slug}\n")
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
        
        # URLs
        profile_url = f"https://polymarket.com/profile/{wallet}" if wallet != 'N/A' else 'N/A'
        tx_url = f"https://polygonscan.com/tx/{tx_hash}" if tx_hash != 'N/A' else 'N/A'
        
        mensaje = f"""
{'='*80}
{emoji} {categoria} DETECTADA {emoji}
{'='*80}
💰 Valor: ${valor:,.2f} USD
📊 Mercado: {self.market_name}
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
        print("🐋 POLYMARKET DEFINITIVE LIVE WHALE DETECTOR")
        print("="*80)
        
        # Obtener información del mercado
        print(f"\n📊 Obteniendo información del mercado: {self.slug}")
        self.market_info = self.obtener_info_mercado_por_slug()
        
        if not self.market_info:
            print("❌ No se pudo obtener información del mercado")
            return
        
        print(f"\n💵 Umbral de ballena: ${self.umbral:,.2f} USD")
        print(f"⏱️  Intervalo de verificación: {INTERVALO_POLLING} segundos")
        print(f"🔑 Condition ID: {self.condition_id[:20]}...")
        
        # Mostrar info del mercado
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
            self.signal_handler(None, None)


def extraer_slug_de_url(url_evento):
    """Extrae el slug de una URL de Polymarket"""
    parsed = urlparse(url_evento)
    path = parsed.path
    slug = path.strip("/").split("/")[-1]
    return slug


def obtener_info_mercados(url_evento):
    """Obtiene información de todos los submercados de un evento"""
    
    # Extraer slug de la URL
    slug = extraer_slug_de_url(url_evento)
    
    if not slug:
        print("❌ Error: No se pudo detectar un slug válido en la URL.")
        return None
    
    print(f"🔍 Slug del evento detectado: {slug}")
    print("⏳ Consultando API...\n")
    
    # Petición a la API
    api_url = f"{GAMMA_API}/events?slug={slug}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    try:
        response = requests.get(api_url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return None
    
    if not data:
        print("❌ La API devolvió una lista vacía. El slug podría ser incorrecto.")
        return None
    
    # Tomar el primer evento
    evento = data[0] if isinstance(data, list) else data
    
    return evento


def mostrar_submercados(evento):
    """Muestra información de todos los submercados y retorna lista de submercados"""
    
    print("="*80)
    print(f"🎯 EVENTO: {evento.get('title')}")
    print(f"🆔 Event ID: {evento.get('id')}")
    print("="*80 + "\n")
    
    markets = evento.get('markets', [])
    
    if not markets:
        print("❌ No se encontraron submercados en este evento.")
        return None
    
    print(f"📊 SUBMERCADOS DISPONIBLES ({len(markets)}):\n")
    
    submercados = []
    
    for idx, market in enumerate(markets, 1):
        # Obtener nombre del submercado
        sub_titulo = market.get("groupItemTitle")
        if not sub_titulo:
            sub_titulo = market.get("question")
        
        slug = market.get("slug")
        condition_id = market.get("conditionId")
        question_id = market.get("questionID")
        active = market.get("active")
        outcomes = market.get("outcomes", [])
        
        status = "🟢 Activo" if active else "🔴 Cerrado/Resuelto"
        
        print(f"[{idx}] {sub_titulo}")
        print(f"    Slug: {slug}")
        print(f"    Condition ID: {condition_id}")
        print(f"    Question ID: {question_id}")
        print(f"    Estado: {status}")
        print(f"    Outcomes: {', '.join(outcomes)}")
        print()
        
        submercados.append({
            'numero': idx,
            'nombre': sub_titulo,
            'slug': slug,
            'condition_id': condition_id,
            'question_id': question_id,
            'active': active,
            'outcomes': outcomes
        })
    
    return submercados


def main():
    print("\n" + "="*80)
    print("🐋 POLYMARKET DEFINITIVE LIVE WHALE DETECTOR")
    print("="*80 + "\n")
    
    # 1. Pedir URL del evento
    url_evento = input("📎 Introduce la URL del evento de Polymarket: ").strip()
    
    if not url_evento:
        print("❌ Error: Debes proporcionar una URL válida.")
        return
    
    # 2. Obtener información de los mercados
    evento = obtener_info_mercados(url_evento)
    
    if not evento:
        return
    
    # 3. Mostrar submercados
    submercados = mostrar_submercados(evento)
    
    if not submercados:
        return
    
    # 4. Pedir selección de submercado
    print("="*80)
    while True:
        try:
            seleccion = input(f"\n🎯 Selecciona el número del submercado (1-{len(submercados)}): ").strip()
            seleccion = int(seleccion)
            
            if 1 <= seleccion <= len(submercados):
                break
            else:
                print(f"❌ Por favor, ingresa un número entre 1 y {len(submercados)}")
        except ValueError:
            print("❌ Por favor, ingresa un número válido")
    
    submercado_elegido = submercados[seleccion - 1]
    
    print(f"\n✅ Has seleccionado: {submercado_elegido['nombre']}")
    print(f"   Slug: {submercado_elegido['slug']}")
    print(f"   Condition ID: {submercado_elegido['condition_id']}")
    
    # 5. Pedir umbral de ballena
    print("\n" + "="*80)
    while True:
        try:
            umbral_input = input("💰 Ingresa el umbral mínimo en USD para detectar ballenas (ej: 1000): ").strip()
            umbral = float(umbral_input)
            
            if umbral > 0:
                break
            else:
                print("❌ El umbral debe ser mayor a 0")
        except ValueError:
            print("❌ Por favor, ingresa un número válido")
    
    print(f"\n✅ Umbral configurado: ${umbral:,.2f} USD")
    print("="*80)
    
    # 6. Iniciar el detector con el submercado elegido
    detector = WhaleDetector(
        condition_id=submercado_elegido['condition_id'],
        slug=submercado_elegido['slug'],
        market_name=submercado_elegido['nombre'],
        umbral=umbral
    )
    
    detector.ejecutar()


if __name__ == "__main__":
    main()
