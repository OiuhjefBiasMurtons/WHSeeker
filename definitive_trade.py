#!/usr/bin/env python3
"""
Polymarket Definitive Trade Analyzer
Analiza los trades más grandes con selección interactiva de submercados
"""

import requests
import json
import time
from datetime import datetime
from urllib.parse import urlparse
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# URLs de API
GAMMA_API = "https://gamma-api.polymarket.com"
DATA_API = "https://data-api.polymarket.com"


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


def obtener_info_mercado(slug):
    """Obtiene información básica del mercado"""
    try:
        url = f"{GAMMA_API}/markets"
        params = {"slug": slug}
        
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


def obtener_trades(condition_id, slug, limit=100):
    """
    Obtiene trades del mercado usando el condition_id con paginación automática
    
    Args:
        condition_id: ID de la condición del mercado
        slug: Slug del mercado (para nombrar el archivo)
        limit: Número máximo de trades a obtener
    
    Returns:
        Tupla (trades, filepath) o (None, None) si hay error
    """
    print(f"\n🔍 Obteniendo trades del mercado...")
    print(f"   Condition ID: {condition_id[:20]}...")
    print(f"   Límite solicitado: {limit} trades")
    
    all_trades = []
    offset = 0
    max_per_request = 500  # Límite máximo de la API
    
    try:
        url = f"{DATA_API}/trades"
        
        # Si solicitan más de 500, hacer múltiples peticiones
        if limit > max_per_request:
            peticiones_necesarias = (limit + max_per_request - 1) // max_per_request
            print(f"   📊 Se necesitan {peticiones_necesarias} peticiones (máx 500 por petición)")
            
            for i in range(peticiones_necesarias):
                trades_restantes = limit - len(all_trades)
                request_limit = min(max_per_request, trades_restantes)
                
                params = {
                    "market": condition_id,
                    "limit": request_limit,
                    "offset": offset
                }
                
                print(f"\n📡 Petición {i+1}/{peticiones_necesarias}: offset={offset}, limit={request_limit}")
                
                response = requests.get(url, params=params, timeout=10)
                
                if response.status_code == 200:
                    trades = response.json()
                    
                    if not trades:
                        print(f"   ⚠️  No hay más trades disponibles (obtenidos: {len(all_trades)})")
                        break
                    
                    all_trades.extend(trades)
                    offset += len(trades)
                    
                    print(f"   ✅ Obtenidos {len(trades)} trades | Total acumulado: {len(all_trades)}")
                    
                    # Si obtuvimos menos de lo solicitado, ya no hay más
                    if len(trades) < request_limit:
                        print(f"   ⚠️  Última página alcanzada (obtenidos: {len(all_trades)})")
                        break
                    
                    # Pausa breve entre peticiones para no saturar la API
                    if i < peticiones_necesarias - 1:
                        time.sleep(0.5)
                else:
                    print(f"   ❌ Error: {response.status_code}")
                    if i == 0:
                        return None, None
                    else:
                        print(f"   ⚠️  Continuando con {len(all_trades)} trades obtenidos")
                        break
        else:
            # Petición única para ≤ 500 trades
            params = {
                "market": condition_id,
                "limit": limit
            }
            
            print(f"\n📡 GET {url}")
            print(f"   Params: market={condition_id[:20]}..., limit={limit}")
            
            response = requests.get(url, params=params, timeout=10)
            
            print(f"📊 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                all_trades = response.json()
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"   Respuesta: {response.text[:300]}")
                return None, None
        
        # Guardar todos los trades obtenidos
        if all_trades:
            # Crear carpeta trades si no existe
            trades_dir = Path("trades")
            trades_dir.mkdir(exist_ok=True)
            
            # Generar nombre de archivo con slug y timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{slug}_{timestamp}.json"
            filepath = trades_dir / filename
            
            # Guardar respuesta
            with open(filepath, 'w') as f:
                json.dump(all_trades, f, indent=2)
            
            print(f"\n✅ Respuesta guardada en: {filepath}")
            print(f"📈 Total de trades obtenidos: {len(all_trades)}")
            
            return all_trades, str(filepath)
        else:
            print("❌ No se obtuvieron trades")
            return None, None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None


def calcular_valor_trade(trade):
    """
    Calcula el valor en USD de un trade
    
    En Polymarket:
    - size: tamaño en USDC (ya está en USD)
    - price: precio del outcome (0-1)
    
    Returns:
        Valor en USD
    """
    try:
        size = float(trade.get('size', 0))
        return size
    except (ValueError, TypeError):
        return 0.0


def analizar_trades(trades):
    """
    Analiza los trades y encuentra los más grandes
    
    Args:
        trades: Lista de trades
    
    Returns:
        Lista de trades ordenados por tamaño (de mayor a menor)
    """
    if not trades:
        return []
    
    # Agregar valor calculado a cada trade
    for trade in trades:
        trade['valor_usd'] = calcular_valor_trade(trade)
    
    # Ordenar por valor (de mayor a menor)
    trades_ordenados = sorted(trades, key=lambda x: x['valor_usd'], reverse=True)
    
    return trades_ordenados


def mostrar_top_trades(trades, top=20):
    """
    Muestra los top N trades más grandes y retorna el texto formateado
    """
    output = []
    output.append(f"\n{'='*80}")
    output.append(f"🐋 TOP {top} TRADES MÁS GRANDES")
    output.append(f"{'='*80}\n")
    
    for i, trade in enumerate(trades[:top], 1):
        valor = trade['valor_usd']
        side = trade.get('side', 'N/A').upper()
        price = float(trade.get('price', 0))
        outcome = trade.get('outcome', 'N/A')
        
        # Timestamp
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
        
        # Emoji según el tamaño
        if valor >= 10000:
            emoji = "🐋"  # Ballena grande
        elif valor >= 5000:
            emoji = "🦈"  # Tiburón
        elif valor >= 1000:
            emoji = "🐟"  # Pez grande
        else:
            emoji = "🐠"  # Pez normal
        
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
        
        # URL del perfil en Polymarket
        profile_url = f"https://polymarket.com/profile/{wallet}" if wallet != 'N/A' else 'N/A'
        
        output.append(f"{emoji} #{i:2d} | ${valor:12,.2f} USD")
        output.append(f"       Lado: {side:4s} | Precio: {price:.4f} ({price*100:.2f}%)")
        output.append(f"       Outcome: {outcome}")
        output.append(f"       Fecha: {timestamp_str}")
        output.append(f"       Usuario: {display_name}")
        output.append(f"       Wallet: {wallet}")
        output.append(f"       Perfil: {profile_url}")
        if tx_hash != 'N/A':
            output.append(f"       TX: {tx_hash[:20]}...{tx_hash[-10:]}")
        output.append("")
    
    text = "\n".join(output)
    print(text)
    return text


def generar_estadisticas(trades):
    """
    Genera estadísticas sobre los trades y retorna el texto formateado
    """
    if not trades:
        return ""
    
    valores = [t['valor_usd'] for t in trades]
    total_volumen = sum(valores)
    promedio = total_volumen / len(valores) if valores else 0
    maximo = max(valores) if valores else 0
    minimo = min(valores) if valores else 0
    
    # Contar por lado
    buys = sum(1 for t in trades if t.get('side', '').upper() == 'BUY')
    sells = sum(1 for t in trades if t.get('side', '').upper() == 'SELL')
    
    output = []
    output.append(f"\n{'='*80}")
    output.append(f"📊 ESTADÍSTICAS")
    output.append(f"{'='*80}\n")
    output.append(f"Total de trades analizados: {len(trades)}")
    output.append(f"Volumen total: ${total_volumen:,.2f}")
    output.append(f"Promedio por trade: ${promedio:,.2f}")
    output.append(f"Trade más grande: ${maximo:,.2f}")
    output.append(f"Trade más pequeño: ${minimo:,.2f}")
    output.append(f"\nDistribución:")
    output.append(f"  COMPRAS (BUY):  {buys:4d} ({buys/len(trades)*100:.1f}%)")
    output.append(f"  VENTAS (SELL):  {sells:4d} ({sells/len(trades)*100:.1f}%)")
    
    text = "\n".join(output)
    print(text)
    return text


def main():
    """Función principal"""
    print("\n" + "="*80)
    print("🐋 POLYMARKET DEFINITIVE TRADE ANALYZER")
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
    
    # 5. Pedir parámetros de análisis
    print("\n" + "="*80)
    
    # Límite de trades a obtener
    while True:
        try:
            limit_input = input("📊 ¿Cuántos trades quieres obtener? (default: 100): ").strip()
            if limit_input == "":
                limit = 100
                break
            limit = int(limit_input)
            if limit > 0:
                break
            else:
                print("❌ El límite debe ser mayor a 0")
        except ValueError:
            print("❌ Por favor, ingresa un número válido")
    
    # Top trades a mostrar
    while True:
        try:
            top_input = input(f"🏆 ¿Cuántos top trades quieres ver? (default: 20): ").strip()
            if top_input == "":
                top = 20
                break
            top = int(top_input)
            if top > 0:
                break
            else:
                print("❌ El número debe ser mayor a 0")
        except ValueError:
            print("❌ Por favor, ingresa un número válido")
    
    print(f"\n✅ Configuración:")
    print(f"   - Trades a obtener: {limit}")
    print(f"   - Top trades a mostrar: {top}")
    print("="*80)
    
    # 6. Obtener información del mercado
    print("\n" + "="*80)
    print("PASO 1: Obtener información del mercado")
    print("="*80)
    
    market = obtener_info_mercado(submercado_elegido['slug'])
    
    if not market:
        print("❌ No se pudo obtener información del mercado")
        return
    
    condition_id = submercado_elegido['condition_id']
    
    print(f"✅ Mercado encontrado: {market.get('question', 'N/A')}")
    print(f"   Condition ID: {condition_id}")
    
    # 7. Obtener trades
    print("\n" + "="*80)
    print("PASO 2: Obtener trades del mercado")
    print("="*80)
    
    trades, filepath = obtener_trades(condition_id, submercado_elegido['slug'], limit=limit)
    
    if not trades:
        print("❌ No se pudieron obtener trades")
        return
    
    print(f"✅ {len(trades)} trades obtenidos")
    
    # 8. Analizar y ordenar
    print("\n" + "="*80)
    print("PASO 3: Analizar y ordenar trades")
    print("="*80)
    
    trades_ordenados = analizar_trades(trades)
    print(f"✅ Trades analizados y ordenados por tamaño")
    
    # 9. Mostrar resultados y capturar salida
    output_lines = []
    output_lines.append("\n🐋 POLYMARKET DEFINITIVE TRADE ANALYZER")
    output_lines.append("="*80)
    output_lines.append(f"\n📊 Evento: {evento.get('title')}")
    output_lines.append(f"📊 Submercado: {submercado_elegido['nombre']}")
    output_lines.append(f"   Slug: {submercado_elegido['slug']}")
    output_lines.append(f"✅ Pregunta: {market.get('question', 'N/A')}")
    output_lines.append(f"   Condition ID: {condition_id}")
    output_lines.append(f"   Total de trades obtenidos: {len(trades)}")
    output_lines.append(f"   Fecha de análisis: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    top_trades_text = mostrar_top_trades(trades_ordenados, top=top)
    output_lines.append(top_trades_text)
    
    # 10. Estadísticas
    stats_text = generar_estadisticas(trades_ordenados)
    output_lines.append(stats_text)
    
    # 11. Guardar salida formateada en archivo .txt
    txt_filepath = filepath.replace('.json', '.txt')
    with open(txt_filepath, 'w', encoding='utf-8') as f:
        f.write("\n".join(output_lines))
    
    print("\n" + "="*80)
    print("✅ ANÁLISIS COMPLETADO")
    print("="*80)
    print("\n💡 Archivos generados:")
    print(f"   - {filepath} (datos JSON)")
    print(f"   - {txt_filepath} (reporte formateado)")


if __name__ == "__main__":
    main()
