# 🚀 IoG API MCP Backend - Servidor FastMCP

Um backend MCP (Model Context Protocol) pronto para uso que integra a IoG API com o Claude via FastMCP.

## 📋 Conteúdo

- **main.py** - Arquivo que você deve usar
- **analise_api_mcp.md** - Análise detalhada da API
- **.env.example** - Template de configuração

---

## ⚡ Quick Start

### 1️⃣ Instalação

```bash
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instalar dependências
pip install fastmcp httpx python-dotenv uvicorn
```

### 2️⃣ Configurar Credenciais

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar .env com suas credenciais reais
nano .env
```

**Preencher com suas credenciais:**
```env
IOG_API_BASE_URL=https://seu-api-url.com
IOG_USERNAME=seu_usuario
IOG_PASSWORD=sua_senha
```

### 3️⃣ Executar o Servidor

```bash
python iog_mcp_server.py
```

Você verá:
```
╔════════════════════════════════════════════╗
║   🚀 Servidor MCP FastMCP - IoG API        ║
║   Versão: 1.0.0                           ║
╚════════════════════════════════════════════╝

INFO:     Uvicorn running on http://0.0.0.0:3001
```

---

## 🔧 Endpoints da API

### 🚨 Alertas

**Listar todos os alertas**
```bash
curl -X GET http://localhost:3001/alert \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Obter alerta específico**
```bash
curl -X GET "http://localhost:3001/alert/by-id?id=alert-123" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Criar novo alerta**
```bash
curl -X POST http://localhost:3001/alert/save \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Variação Abrupta",
    "description": "Alerta para variação abrupta de 30%",
    "type": "AbruptVariation"
  }'
```

---

## 📚 Ferramentas Disponíveis

### 1. **Alertas** (🚨)

```python
# Listar alertas
list_alerts(alert_id=None, page=1, page_size=50)

# Criar alerta
create_alert(name="...", description="...", alert_type="...")

# Atualizar alerta
update_alert(alert_id="...", name="...", description="...")

# Deletar alerta
delete_alert(alert_id="...")
```

### 2. **Status de Contabilização** (📊)

```python
# Obter status com filtros
get_accountant_status(
    serial=None,
    page=1,
    page_size=50,
    start_date=None,
    end_date=None
)
```

### 3. **Balanço de Energia** (⚡)

```python
# Balanço de um transformador
get_energy_balance(
    transformer_id="...",
    start_date="2024-01-01",
    end_date="2024-01-31"
)

# Verificar disponibilidade de leitura
check_reading_availability(
    transformer_id="...",
    check_date="2024-01-15"
)
```

### 4. **Variações Médias** (📈)

```python
# Variação diária
get_daily_variation(serial="...", page=1, page_size=50)

# Variação semanal
get_weekly_variation(serial="...", page=1, page_size=50)

# Variação mensal
get_monthly_variation(serial="...", page=1, page_size=50)
```

### 5. **Variação Abrupta** (🔴)

```python
# Obter configuração
get_abrupt_variation_config()

# Atualizar configuração
update_abrupt_variation_config(percentage=30, interval_hours=24)

# Executar detecção
execute_abrupt_variation_detection()
```

### 6. **Calendários** (📅)

```python
# Listar calendários ativos
list_active_calendars(serial=None)
```

### 7. **Geografias** (🗺️)

```python
# Superintendências
list_superintendences()

# Cidades
list_cities(superintendence=None)

# Regionais
list_regionals(superintendence=None)
```

---

## 🔗 Como Conectar no Claude.ai

### Opção 1: Claude.ai Web Interface

1. Acesse [claude.ai](https://claude.ai)
2. Vá para **Settings → Connected Applications**
3. Clique em **Add MCP Server**
4. Configure:
   - **Name:** IoG API
   - **URL:** `http://localhost:3001`
   - **Type:** HTTP Server

### Opção 2: Em um Artifact React/Node.js

```javascript
// Chamar as ferramentas do servidor MCP
const response = await fetch('http://localhost:3001/tools/list_alerts', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        page: 1,
        page_size: 50
    })
});

const data = await response.json();
console.log(data);
```

### Opção 3: Via Command Line (MCP Inspector)

```bash
mcp inspect http://localhost:3001
```

---

## 🛡️ Segurança

### ✅ Boas Práticas

1. **Nunca commitar `.env`**
   ```bash
   echo ".env" >> .gitignore
   ```

2. **Use secrets em produção**
   - AWS Secrets Manager
   - Azure Key Vault
   - Railway Secrets
   - Render Secrets

3. **HTTPS em produção**
   ```python
   # main.py deve usar HTTPS
   uvicorn.run(app, ssl_keyfile="...", ssl_certfile="...")
   ```

4. **Rate Limiting**
   ```python
   from slowapi import Limiter
   from slowapi.util import get_remote_address
   
   limiter = Limiter(key_func=get_remote_address)
   ```

---

## 🐛 Troubleshooting

### ❌ "Connection refused"
```
Erro: Connection refused at http://localhost:3001
```
**Solução:** Certifique-se que o servidor está rodando
```bash
python iog_mcp_server.py
```

### ❌ "Login failed"
```
Erro: API Error: 401 Unauthorized
```
**Solução:** Verificar credenciais no `.env`
- Usuário/senha estão corretos?
- API está online?
- Permissões suficientes?

### ❌ "Token expired"
```
Erro: 401 Unauthorized - Token expirado
```
**Solução:** Aumentar tempo de vida do token ou implementar refresh automático

### ❌ Timeout
```
Erro: Connection timeout after 30s
```
**Solução:** Aumentar timeout em `iog_mcp_server.py`
```python
async with httpx.AsyncClient(timeout=60) as client:
```

---

## 📊 Monitoramento

### Logs em Produção

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("IoG MCP")

logger.info(f"✅ Login bem-sucedido")
logger.error(f"❌ Erro: {error}")
```

### Métricas

```bash
# Ver requisições
tail -f logs/mcp.log | grep "GET\|POST\|PUT\|DELETE"
```

---

## 🚀 Deploy

### Railway.app (Recomendado)

1. **Preparar projeto**
```bash
echo "fastmcp==0.1.0
httpx==0.24.0
python-dotenv==1.0.0
uvicorn==0.23.2" > requirements.txt
```

2. **Criar Procfile**
```
web: python iog_mcp_server.py
```

3. **Deploy**
```bash
railway link
railway up
```

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY iog_mcp_server.py .
COPY .env .

EXPOSE 3001

CMD ["python", "iog_mcp_server.py"]
```

```bash
docker build -t iog-mcp .
docker run -p 3001:3001 --env-file .env iog-mcp
```

---

## 📖 Referências

- [FastMCP Documentation](https://pypi.org/project/fastmcp/)
- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [Anthropic API](https://docs.anthropic.com/)
- [Swagger/OpenAPI](https://swagger.io/)

---

## 🤝 Suporte

Problemas? Dúvidas?

1. Verificar logs do servidor
2. Validar `.env` com credenciais corretas
3. Testar endpoint manualmente com `curl`
4. Ativar `MCP_DEBUG=true` no `.env`

---

## 📝 Licença

MIT License - Uso livre e comercial
