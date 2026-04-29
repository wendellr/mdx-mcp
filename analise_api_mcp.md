# 📊 Análise da API IoG + Guia para MCP com fastMCP

## 🎯 Resumo da API

**Nome:** IoG API MDC Controller  
**Versão:** v2  
**Total de Endpoints:** 608  
**Autenticação:** JWT Bearer Token  

---

## 🔐 Segurança

A API usa **JWT Bearer Token** no header `Authorization`:
```
Authorization: Bearer {seu_token_jwt}
```

### ✅ Implementação no MCP:
1. Armazenar credenciais em variáveis de ambiente
2. Fazer login para obter o token
3. Incluir o token em todas as requisições

---

## 📋 Principais Categorias de Endpoints

### 1. **AbruptVariationConfig** (Detecção de Variações)
- `GET /abruptvariation/get-abrupt-variation-config` - Obter config
- `PUT /abruptvariation/update-abrupt-variation-config` - Atualizar config
- `GET /abruptvariation/execute-abrupt-variation-job` - Executar detecção

### 2. **AccountantStatus** (Status de Contabilização)
- `GET /accountant-status` - Listar com paginação/filtros
- `GET /accountant-status/all-no-pagination` - Listar tudo

### 3. **ActiveCalendar** (Calendários Ativos)
- `GET /activecalendar` - Listar todos
- `GET /activecalendar/by-serial` - Obter por ID
- `PUT /activecalendar/update` - Atualizar
- `PUT /activecalendar/delete-by-serial` - Deletar

### 4. **AddressMeter** (Localização de Medidores)
- `GET /address-meters/superintendences` - Listrar superintendências
- `GET /address-meters/cities` - Listar cidades
- `GET /address-meters/regionals` - Listar regionais
- `GET /address-meters/sectionals` - Listar setores

### 5. **Alert** (Alertas)
- `GET /alert` - Listar todos
- `GET /alert/by-id` - Obter por ID
- `POST /alert/save` - Criar novo
- `PUT /alert/update` - Atualizar
- `PUT /alert/delete-by-id` - Deletar
- `GET /alert/get-page-alert` - Obter página

### 6. **AverageVariation** (Variações Médias)
- `GET /average-variation/daily` - Dados diários
- `GET /average-variation/weekly` - Dados semanais
- `GET /average-variation/monthly` - Dados mensais
- `GET /average-variation/dashboard-charts` - Gráficos do dashboard

### 7. **Balance** (Balanço de Energia)
- `POST /balance/check-date-effectiveness` - Verificar disponibilidade
- `POST /balance/get-by-date-time` - Balanço por data/hora
- `POST /balance/get-by-date-time-intervals` - Balanço em intervalos
- `POST /balance/get-by-date-time-for-group` - Balanço por grupo
- `POST /balance/check-date-effectiveness-for-region` - Verificar região

---

## 🚀 Como Criar um MCP Backend com fastMCP

### Pré-requisitos:
```bash
pip install fastmcp httpx python-dotenv
```

### Estrutura do Projeto:
```
mcp-backend/
├── .env                 # Credenciais (não commit!)
├── main.py             # Servidor MCP principal
├── api_client.py       # Cliente HTTP para a API
└── tools.py            # Definição das ferramentas
```

---

## 📝 Arquivo `main.py` - Servidor MCP

```python
from fastmcp import FastMCP
import httpx
import os
from dotenv import load_dotenv
import json

load_dotenv()

# Inicializar FastMCP
mcp = FastMCP("IoG API MCP", "1.0.0")

class IogAPIClient:
    def __init__(self):
        self.base_url = os.getenv("IOG_API_BASE_URL", "https://api.iog.com")
        self.username = os.getenv("IOG_USERNAME")
        self.password = os.getenv("IOG_PASSWORD")
        self.token = None
        self.client = httpx.AsyncClient()
    
    async def login(self):
        """Autenticar e obter JWT token"""
        try:
            response = await self.client.post(
                f"{self.base_url}/login",  # Ajustar endpoint conforme sua API
                json={"username": self.username, "password": self.password}
            )
            response.raise_for_status()
            data = response.json()
            self.token = data.get("token")
            print(f"✅ Login bem-sucedido")
            return True
        except Exception as e:
            print(f"❌ Erro ao fazer login: {e}")
            return False
    
    async def get_headers(self):
        """Retorna headers com autenticação"""
        if not self.token:
            await self.login()
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    async def request(self, method: str, endpoint: str, **kwargs):
        """Fazer requisição autenticada"""
        headers = await self.get_headers()
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = await self.client.request(method, url, headers=headers, **kwargs)
            response.raise_for_status()
            return response.json() if response.content else {}
        except httpx.HTTPError as e:
            return {"error": str(e)}

# Instância global do cliente
api_client = IogAPIClient()

# ============================================================
# 🔧 FERRAMENTAS (Tools) - Expor para Claude/MCP
# ============================================================

@mcp.tool()
async def get_alerts(alert_id: str = None) -> dict:
    """
    Obter alertas da API.
    
    Args:
        alert_id: ID específico do alerta (opcional)
    
    Returns:
        Dados do(s) alerta(s)
    """
    endpoint = f"/alert/by-id?id={alert_id}" if alert_id else "/alert"
    return await api_client.request("GET", endpoint)

@mcp.tool()
async def create_alert(alert_name: str, description: str, alert_type: str) -> dict:
    """
    Criar um novo alerta.
    
    Args:
        alert_name: Nome do alerta
        description: Descrição
        alert_type: Tipo de alerta
    
    Returns:
        Alerta criado
    """
    return await api_client.request(
        "POST",
        "/alert/save",
        json={
            "name": alert_name,
            "description": description,
            "type": alert_type
        }
    )

@mcp.tool()
async def get_accountant_status(serial: str = None, page: int = 1, page_size: int = 50) -> dict:
    """
    Obter status de contabilização com paginação.
    
    Args:
        serial: Serial do medidor (opcional)
        page: Número da página
        page_size: Itens por página
    
    Returns:
        Lista de status de contabilização
    """
    params = {
        "page": page,
        "pageSize": page_size
    }
    if serial:
        params["serial"] = serial
    
    return await api_client.request(
        "GET",
        "/accountant-status",
        params=params
    )

@mcp.tool()
async def get_balance(transformer_id: str, start_date: str, end_date: str) -> dict:
    """
    Obter balanço de energia para um transformador em um período.
    
    Args:
        transformer_id: ID do transformador
        start_date: Data inicial (ISO format: YYYY-MM-DD)
        end_date: Data final (ISO format: YYYY-MM-DD)
    
    Returns:
        Dados de balanço de energia
    """
    return await api_client.request(
        "POST",
        "/balance/get-by-date-time",
        json={
            "transformerId": transformer_id,
            "startDateTime": start_date,
            "endDateTime": end_date
        }
    )

@mcp.tool()
async def get_average_variation_daily(serial: str, page: int = 1, page_size: int = 50) -> dict:
    """
    Obter variação média diária de um medidor.
    
    Args:
        serial: Serial do medidor
        page: Número da página
        page_size: Itens por página
    
    Returns:
        Dados de variação diária
    """
    return await api_client.request(
        "GET",
        "/average-variation/daily",
        params={
            "serial": serial,
            "page": page,
            "pageSize": page_size
        }
    )

@mcp.tool()
async def get_abrupt_variation_config() -> dict:
    """
    Obter configuração de detecção de variação abrupta.
    
    Returns:
        Configuração atual
    """
    return await api_client.request("GET", "/abruptvariation/get-abrupt-variation-config")

@mcp.tool()
async def update_abrupt_variation_config(percentage: int, interval_hours: int) -> dict:
    """
    Atualizar configuração de detecção de variação abrupta.
    
    Args:
        percentage: Percentual de variação (1-100)
        interval_hours: Intervalo em horas (1-24)
    
    Returns:
        Resultado da atualização
    """
    return await api_client.request(
        "PUT",
        "/abruptvariation/update-abrupt-variation-config",
        params={
            "percentageValue": percentage,
            "interval": interval_hours
        }
    )

@mcp.tool()
async def execute_abrupt_variation_job() -> dict:
    """
    Executar job de detecção de variação abrupta.
    
    Returns:
        Alarmes detectados
    """
    return await api_client.request("GET", "/abruptvariation/execute-abrupt-variation-job")

@mcp.tool()
async def get_active_calendar(serial: str = None) -> dict:
    """
    Obter calendários ativos.
    
    Args:
        serial: Serial específico (opcional)
    
    Returns:
        Dados do(s) calendário(s)
    """
    if serial:
        endpoint = f"/activecalendar/by-serial?serial={serial}"
    else:
        endpoint = "/activecalendar"
    
    return await api_client.request("GET", endpoint)

@mcp.tool()
async def get_superintendences() -> dict:
    """
    Listar todas as superintendências.
    
    Returns:
        Lista de superintendências
    """
    return await api_client.request("GET", "/address-meters/superintendences")

@mcp.tool()
async def get_cities(superintendence: str = None) -> dict:
    """
    Listar cidades, opcionalmente filtradas por superintendência.
    
    Args:
        superintendence: Nome da superintendência (opcional)
    
    Returns:
        Lista de cidades
    """
    params = {}
    if superintendence:
        params["superintendence"] = superintendence
    
    return await api_client.request(
        "GET",
        "/address-meters/cities",
        params=params
    )

# ============================================================
# 🚀 Executar Servidor
# ============================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(mcp.app, host="0.0.0.0", port=3001)
```

---

## 🔧 Arquivo `.env` - Variáveis de Ambiente

```env
# Credenciais da API IoG
IOG_API_BASE_URL=https://seu-api-url.com
IOG_USERNAME=seu_usuario
IOG_PASSWORD=sua_senha

# Configuração do MCP
MCP_HOST=0.0.0.0
MCP_PORT=3001
```

⚠️ **IMPORTANTE:** Nunca commitar `.env` no Git!

---

## 🌐 Como Conectar no Claude.ai

### Opção 1: SSE (Server-Sent Events)
```python
# No main.py, expor como SSE para Claude
@app.get("/sse")
async def sse_endpoint(request: Request):
    async def event_generator():
        yield f"data: {json.dumps({'type': 'tools', 'tools': list_tools()})}\n\n"
    return StreamingResponse(event_generator())
```

### Opção 2: JSON HTTP Server
Sua aplicação Claude.ai pode chamar o servidor MCP via HTTP.

### Opção 3: Usar como Artifact com Anthropic SDK
```javascript
// No artifact React/Node.js
const response = await fetch('http://localhost:3001/alert', {
    method: 'GET',
    headers: { 'Authorization': 'Bearer YOUR_TOKEN' }
});
```

---

## 🎯 Próximos Passos

1. **Ajustar endpoints de login** conforme sua API real
2. **Adicionar mais tools** conforme necessário
3. **Implementar cache** de token para evitar múltiplos logins
4. **Adicionar error handling** robusto
5. **Criar testes** para cada ferramenta
6. **Deployar** em servidor (Railway, Render, AWS Lambda, etc)

---

## 📚 Referências

- [fastMCP Documentation](https://pypi.org/project/fastmcp/)
- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [Anthropic API Docs](https://docs.anthropic.com/)
- [OpenAPI/Swagger Spec](https://swagger.io/)

