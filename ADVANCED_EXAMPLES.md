# 🎯 Exemplos Avançados - IoG API MCP

## 📌 Casos de Uso Comuns

### 1. 🔍 Monitorar Variações Abruptas de Energia

**Cenário:** Você quer monitorar se há variações abruptas e ser notificado via Telegram

```python
import asyncio
from datetime import datetime, timedelta

async def monitor_abrupt_variations():
    """
    Monitorar variações abruptas a cada hora
    """
    # Configurar detector
    config_result = await update_abrupt_variation_config(
        percentage=30,      # 30% de variação
        interval_hours=1    # a cada 1 hora
    )
    print(f"Config atualizada: {config_result}")
    
    # Loop de monitoramento
    while True:
        # Executar detecção
        alarms = await execute_abrupt_variation_detection()
        
        if alarms.get('data'):
            print(f"⚠️ ALARMES DETECTADOS: {len(alarms['data'])}")
            
            # Criar alerta para cada alarme
            for alarm in alarms['data']:
                await create_alert(
                    name=f"Variação Abrupta - {alarm.get('meter_serial')}",
                    description=f"Variação de {alarm.get('variation')}% detectada",
                    alert_type="AbruptVariation"
                )
        
        # Aguardar 1 hora
        await asyncio.sleep(3600)

# Executar
# asyncio.run(monitor_abrupt_variations())
```

---

### 2. 📊 Gerar Relatório de Balanço Mensal

**Cenário:** Gerar relatório de consumo/geração para um período

```python
async def generate_monthly_balance_report(transformer_id: str, month: str):
    """
    month: "2024-01"
    """
    start_date = f"{month}-01"
    
    # Calcular último dia do mês
    from datetime import date
    year, month_num = map(int, month.split('-'))
    if month_num == 12:
        end_date = f"{year+1}-01-01"
    else:
        end_date = f"{year}-{month_num+1:02d}-01"
    
    # Obter balanço
    balance = await get_energy_balance(
        transformer_id=transformer_id,
        start_date=start_date,
        end_date=end_date
    )
    
    # Formatar relatório
    report = f"""
    ═══════════════════════════════════════════════════════
    📊 RELATÓRIO DE BALANÇO DE ENERGIA
    ═══════════════════════════════════════════════════════
    
    Transformador: {transformer_id}
    Período: {month}
    
    ⚡ DADOS:
    • Energia Consumida: {balance['data'].get('energyConsumed')} kWh
    • Energia Gerada: {balance['data'].get('energyGenerated')} kWh
    • Perdas: {balance['data'].get('losses')} kWh
    • Balanço Líquido: {balance['data'].get('netBalance')} kWh
    
    ═══════════════════════════════════════════════════════
    """
    
    return report

# Uso:
# report = await generate_monthly_balance_report("TRF-001", "2024-01")
# print(report)
```

---

### 3. 🔴 Detectar Anomalias em Múltiplos Medidores

**Cenário:** Verificar variações em vários medidores simultaneamente

```python
async def detect_anomalies_batch(serials: list, start_date: str, end_date: str):
    """
    Verificar variações em múltiplos medidores
    """
    results = {}
    
    for serial in serials:
        # Obter variações
        daily = await get_daily_variation(serial=serial, page=1, page_size=30)
        
        # Analisar
        anomalies = []
        if daily.get('data'):
            for record in daily['data']:
                # Se variação > 20%, é anomalia
                if record.get('variation_percentage', 0) > 20:
                    anomalies.append(record)
        
        results[serial] = {
            'total_records': len(daily.get('data', [])),
            'anomalies_found': len(anomalies),
            'details': anomalies
        }
    
    return results

# Uso:
# serials = ["METER-001", "METER-002", "METER-003"]
# anomalies = await detect_anomalies_batch(serials, "2024-01-01", "2024-01-31")
# for serial, data in anomalies.items():
#     print(f"{serial}: {data['anomalies_found']} anomalias")
```

---

### 4. 🗺️ Análise Geográfica (Superintendência → Cidade → Regional)

**Cenário:** Estruturar dados por região geográfica

```python
async def build_geographic_structure():
    """
    Construir árvore de estrutura geográfica
    """
    # Obter superintendências
    super_result = await list_superintendences()
    superintendences = super_result.get('data', [])
    
    structure = {}
    
    for super_name in superintendences:
        print(f"📍 Superintendência: {super_name}")
        
        # Obter cidades
        cities_result = await list_cities(superintendence=super_name)
        cities = cities_result.get('data', [])
        
        # Obter regionais
        regionals_result = await list_regionals(superintendence=super_name)
        regionals = regionals_result.get('data', [])
        
        structure[super_name] = {
            'cities': cities,
            'regionals': regionals,
            'total_cities': len(cities),
            'total_regionals': len(regionals)
        }
    
    return structure

# Uso:
# structure = await build_geographic_structure()
# print(json.dumps(structure, indent=2, ensure_ascii=False))
```

---

### 5. 📈 Dashboard em Tempo Real

**Cenário:** Atualizar dashboard com dados em tempo real

```python
async def realtime_dashboard_data(transformer_id: str):
    """
    Coletar dados para dashboard
    """
    today = datetime.now().strftime("%Y-%m-%d")
    
    # Coletar dados em paralelo
    import asyncio
    
    balance, availability, alarms = await asyncio.gather(
        get_energy_balance(transformer_id, today, today),
        check_reading_availability(transformer_id, today),
        execute_abrupt_variation_detection()
    )
    
    dashboard = {
        'timestamp': datetime.now().isoformat(),
        'transformer': transformer_id,
        'balance': balance.get('data'),
        'reading_availability': availability.get('data'),
        'active_alarms': len(alarms.get('data', [])),
        'status': 'healthy' if len(alarms.get('data', [])) == 0 else 'warning'
    }
    
    return dashboard

# Uso com atualização periódica:
async def update_dashboard_loop():
    while True:
        data = await realtime_dashboard_data("TRF-001")
        print(json.dumps(data, indent=2))
        await asyncio.sleep(300)  # A cada 5 minutos
```

---

### 6. 🔔 Sistema de Alertas Inteligente

**Cenário:** Criar alertas automáticos baseado em regras

```python
async def intelligent_alert_system(transformer_id: str):
    """
    Sistema que monitora múltiplas métricas
    """
    
    # Regras de negócio
    rules = {
        'abrupt_variation': {'threshold': 30, 'action': 'create_alert'},
        'high_loss': {'threshold': 15, 'action': 'create_alert'},
        'low_availability': {'threshold': 80, 'action': 'warn'}
    }
    
    # Coletar dados
    balance = await get_energy_balance(
        transformer_id, 
        datetime.now().strftime("%Y-%m-%d"),
        datetime.now().strftime("%Y-%m-%d")
    )
    
    availability = await check_reading_availability(
        transformer_id,
        datetime.now().strftime("%Y-%m-%d")
    )
    
    # Avaliar regras
    alerts_triggered = []
    
    # Regra 1: Variação Abrupta
    abrupt = await execute_abrupt_variation_detection()
    if len(abrupt.get('data', [])) > 0:
        alerts_triggered.append({
            'type': 'abrupt_variation',
            'severity': 'high',
            'count': len(abrupt.get('data', []))
        })
    
    # Regra 2: Perdas elevadas
    losses = balance.get('data', {}).get('losses', 0)
    if losses > 15:
        alerts_triggered.append({
            'type': 'high_loss',
            'severity': 'medium',
            'value': losses
        })
    
    # Regra 3: Disponibilidade baixa
    avail = availability.get('data', {}).get('availability_percentage', 100)
    if avail < 80:
        alerts_triggered.append({
            'type': 'low_availability',
            'severity': 'medium',
            'value': avail
        })
    
    # Criar alertas
    for alert in alerts_triggered:
        await create_alert(
            name=f"{alert['type'].upper()} - {transformer_id}",
            description=f"Regra acionada: {alert['type']} com severidade {alert['severity']}",
            alert_type="Automatic"
        )
    
    return {
        'transformer': transformer_id,
        'alerts_triggered': len(alerts_triggered),
        'details': alerts_triggered
    }
```

---

### 7. 📥 Importar/Sincronizar Dados

**Cenário:** Exportar dados para banco de dados local

```python
import sqlite3
from datetime import datetime

async def sync_to_local_database(db_path: str = "iog_data.db"):
    """
    Sincronizar dados da API para SQLite local
    """
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Criar tabelas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id TEXT PRIMARY KEY,
            name TEXT,
            description TEXT,
            type TEXT,
            created_at TIMESTAMP,
            updated_at TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accountant_status (
            id INTEGER PRIMARY KEY,
            serial TEXT,
            status TEXT,
            date TIMESTAMP
        )
    ''')
    
    # Sincronizar alertas
    alerts = await list_alerts(page_size=100)
    
    for alert in alerts.get('data', []):
        cursor.execute('''
            INSERT OR REPLACE INTO alerts 
            (id, name, description, type, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            alert.get('id'),
            alert.get('name'),
            alert.get('description'),
            alert.get('type'),
            datetime.now(),
            datetime.now()
        ))
    
    # Sincronizar status
    status = await get_accountant_status(page_size=100)
    
    for record in status.get('data', []):
        cursor.execute('''
            INSERT INTO accountant_status 
            (serial, status, date)
            VALUES (?, ?, ?)
        ''', (
            record.get('serial'),
            record.get('status'),
            datetime.now()
        ))
    
    conn.commit()
    conn.close()
    
    return f"✅ Dados sincronizados para {db_path}"

# Uso:
# result = await sync_to_local_database()
# print(result)
```

---

### 8. 📧 Notificações via Email

**Cenário:** Enviar alertas por email

```python
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

async def send_alert_email(alert_data: dict, recipient: str):
    """
    Enviar alerta por email
    """
    
    sender_email = os.getenv("EMAIL_ADDRESS")
    sender_password = os.getenv("EMAIL_PASSWORD")
    
    # Criar mensagem
    message = MIMEMultipart("alternative")
    message["Subject"] = f"⚠️ Alerta IoG: {alert_data['name']}"
    message["From"] = sender_email
    message["To"] = recipient
    
    # Corpo do email
    text = f"""
    Alerta Acionado: {alert_data['name']}
    
    Descrição: {alert_data['description']}
    Tipo: {alert_data['type']}
    Timestamp: {datetime.now().isoformat()}
    
    ---
    IoG API Monitoring System
    """
    
    part = MIMEText(text, "plain")
    message.attach(part)
    
    # Enviar
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient, message.as_string())
        print(f"✅ Email enviado para {recipient}")
        return True
    except Exception as e:
        print(f"❌ Erro ao enviar email: {e}")
        return False

# Adicionar ao .env:
# EMAIL_ADDRESS=seu_email@gmail.com
# EMAIL_PASSWORD=sua_senha_app_gmail
```

---

## 🔗 Integração com Claude

```python
# Em um artifact ou notebook
from anthropic import Anthropic

client = Anthropic()

conversation_history = []

def chat_with_claude(user_message: str):
    """
    Enviar mensagem para Claude com acesso às ferramentas MCP
    """
    
    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=2048,
        system="""
        Você é um assistente especializado em análise de dados de energia elétrica.
        Tem acesso a um sistema de monitoramento IoG que fornece dados de:
        - Balanço de energia (consumo, geração, perdas)
        - Variações médias (diárias, semanais, mensais)
        - Detecção de variações abruptas
        - Alertas e status de contabilização
        
        Use os dados para fornecer insights e recomendações.
        """,
        messages=conversation_history
    )
    
    assistant_message = response.content[0].text
    conversation_history.append({
        "role": "assistant",
        "content": assistant_message
    })
    
    return assistant_message

# Exemplos de uso:
# resultado = chat_with_claude("Qual foi o balanço de energia de janeiro para o transformador TRF-001?")
# resultado = chat_with_claude("Detectou alguma anomalia nos últimos 7 dias?")
# resultado = chat_with_claude("Crie um alerta para variações acima de 25%")
```

---

## 🧪 Testing

```python
import pytest
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_get_alerts():
    """Testar obtenção de alertas"""
    result = await list_alerts()
    assert result.get('success') is True
    assert isinstance(result.get('data'), list)

@pytest.mark.asyncio
async def test_create_alert():
    """Testar criação de alerta"""
    result = await create_alert(
        name="Test Alert",
        description="Test",
        alert_type="Test"
    )
    assert result.get('success') is True

@pytest.mark.asyncio
async def test_energy_balance():
    """Testar balanço de energia"""
    result = await get_energy_balance(
        transformer_id="TEST-001",
        start_date="2024-01-01",
        end_date="2024-01-31"
    )
    assert 'error' not in result or result.get('error') is False

# Executar testes:
# pytest tests/ -v
```

---

## 📚 Mais Informações

Consulte os arquivos:
- `README.md` - Setup e basics
- `analise_api_mcp.md` - Análise da API
- `iog_mcp_server.py` - Código completo com todas as ferramentas
