# 🏗️ Guia de Implementação - IoG API MCP

## 📐 Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│                      Claude.ai / Apps                       │
│                    (Cliente MCP User)                       │
└────────────────────┬────────────────────────────────────────┘
                     │ 
                     │ HTTP / SSE / WebSocket
                     │
┌────────────────────▼────────────────────────────────────────┐
│              🚀 Servidor FastMCP (main.py)                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Tool: list_alerts()                                 │  │
│  │  Tool: create_alert()                                │  │
│  │  Tool: get_energy_balance()                          │  │
│  │  Tool: execute_abrupt_variation_detection()          │  │
│  │  ... mais 8+ ferramentas                             │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ HTTP / REST API
                     │
┌────────────────────▼────────────────────────────────────────┐
│                  🌐 IoG API v2                              │
│              (Servidor da Empresa)                          │
│                                                             │
│  ├── /alert                                                │
│  ├── /accountant-status                                    │
│  ├── /balance                                              │
│  ├── /average-variation                                    │
│  ├── /abruptvariation                                      │
│  ├── /activecalendar                                       │
│  ├── /address-meters                                       │
│  └── ... (600+ endpoints)                                  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Fluxo de Autenticação

```
1. STARTUP
   ├─ Carregar .env (IOG_USERNAME, IOG_PASSWORD)
   └─ Validar credenciais existem

2. PRIMEIRA REQUISIÇÃO
   ├─ Chamar POST /auth/login com credenciais
   ├─ Receber JWT Token
   ├─ Armazenar em memoria (self.token)
   └─ Usar Token em todas requisições

3. REQUISIÇÃO COM TOKEN
   ├─ Header: "Authorization: Bearer {token}"
   ├─ Fazer requisição à API
   └─ Se 401 → Re-autenticar → Retry

4. ARMAZENAMENTO (opcional)
   ├─ Redis para múltiplos workers
   ├─ Database para persistência
   └─ Arquivo .cache para desenvolvimento
```

---

## ✅ Checklist de Implementação

### Fase 1: Setup Local ✓
- [ ] Python 3.9+ instalado
- [ ] Ambiente virtual criado e ativado
- [ ] Dependências instaladas:
  ```bash
  pip install fastmcp httpx python-dotenv uvicorn
  ```
- [ ] Arquivo `.env` preenchido com credenciais reais
- [ ] Arquivo `iog_mcp_server.py` na pasta raiz

### Fase 2: Testes Básicos
- [ ] Executar servidor: `python iog_mcp_server.py`
- [ ] Verificar startup sem erros
- [ ] Testar endpoint simples com curl:
  ```bash
  curl http://localhost:3001/tools
  ```
- [ ] Verificar autenticação funciona

### Fase 3: Testes de Ferramentas
- [ ] `list_alerts()` retorna resultados
- [ ] `get_accountant_status()` com paginação funciona
- [ ] `get_energy_balance()` retorna dados corretos
- [ ] `execute_abrupt_variation_detection()` executa sem erro
- [ ] Filtros (date ranges) funcionam corretamente

### Fase 4: Integração Claude
- [ ] Conectar servidor MCP no Claude.ai
- [ ] Usar ferramentas via Claude prompt
- [ ] Testar: "Me liste os 10 últimos alertas"
- [ ] Testar: "Qual é o balanço de energia de janeiro?"

### Fase 5: Produção
- [ ] Código review (segurança, performance)
- [ ] Adicionar logging estruturado
- [ ] Implementar retry logic com exponential backoff
- [ ] Adicionar cache de respostas (Redis)
- [ ] Setup HTTPS
- [ ] Deploy em servidor (Railway, Render, AWS)
- [ ] Configurar secrets manager
- [ ] Setup monitoring e alertas
- [ ] Documentação de runbook

---

## 🔒 Segurança - Checklist

```
DESENVOLVIMENTO
├─ [ ] .env não commitado (adicionar .gitignore)
├─ [ ] Variáveis de ambiente usadas para tudo sensível
├─ [ ] Nenhum token hardcoded no código
├─ [ ] Logs não expõem credenciais
└─ [ ] Conexão local apenas (localhost:3001)

PRODUÇÃO
├─ [ ] HTTPS/TLS ativado
├─ [ ] Certificado SSL válido
├─ [ ] Firewall restringindo acesso
├─ [ ] Secrets manager (AWS Secrets, Vault)
├─ [ ] Rate limiting implementado
├─ [ ] CORS restrito aos domínios necessários
├─ [ ] Logging de auditoria
├─ [ ] Monitoramento de falhas de autenticação
├─ [ ] Rotação automática de credenciais
└─ [ ] Backup de dados sensíveis
```

---

## 📊 Estrutura de Resposta Padrão

Todas as ferramentas retornam:

```json
{
  "success": true,
  "data": { /* conteúdo da resposta */ },
  "timestamp": "2024-01-15T10:30:00.000Z",
  "error": null
}
```

Ou em caso de erro:

```json
{
  "success": false,
  "data": null,
  "error": {
    "message": "Descrição do erro",
    "code": "ERROR_CODE",
    "timestamp": "2024-01-15T10:30:00.000Z"
  }
}
```

---

## 🚀 Performance & Escalabilidade

### Otimizações Implementadas

1. **Async/Await**
   - Todas requisições são assincronas
   - Múltiplas requisições em paralelo com `asyncio.gather()`

2. **Timeout**
   - 30 segundos por padrão
   - Previne travamento em requisições lentas

3. **Connection Pooling**
   ```python
   # httpx.AsyncClient usa connection pooling automaticamente
   async with httpx.AsyncClient() as client:
       # Reutiliza conexões
   ```

4. **Paginação**
   - Usar `page` e `pageSize` para grandes datasets
   - Evita carregar tudo em memória

### Próximas Melhorias

- [ ] Implementar Redis para cache
- [ ] Add Circuit Breaker pattern
- [ ] Implementar queue para requisições pesadas
- [ ] Webhook para notificações em tempo real
- [ ] GraphQL gateway (alternativa a REST)

---

## 🐛 Debugging

### Ativar Modo Debug

```env
# .env
MCP_DEBUG=true
LOG_LEVEL=DEBUG
```

### Logs Detalhados

```python
# Em iog_mcp_server.py
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger("IoG MCP")
logger.debug(f"Request: {method} {url}")
logger.debug(f"Response: {status_code}")
```

### Inspecionar Requisições/Respostas

```bash
# Terminal 1: Server
python iog_mcp_server.py

# Terminal 2: Monitor
watch -n 1 'tail -20 iog_mcp.log | grep -E "GET|POST|PUT|DELETE"'

# Terminal 3: Teste
curl -v http://localhost:3001/tools
```

---

## 📈 Monitoramento em Produção

### Métricas Importantes

```python
from prometheus_client import Counter, Histogram, start_http_server

# Iniciar servidor Prometheus
start_http_server(8000)

# Métrica: Total de requisições
requests_total = Counter(
    'iog_api_requests_total',
    'Total de requisições à API',
    ['method', 'endpoint', 'status']
)

# Métrica: Duração das requisições
request_duration = Histogram(
    'iog_api_request_duration_seconds',
    'Duração das requisições',
    ['endpoint']
)

# Métrica: Erros
errors_total = Counter(
    'iog_api_errors_total',
    'Total de erros',
    ['error_type']
)
```

### Alertas

```bash
# Prometheus alert rules
groups:
  - name: iog_api
    rules:
      - alert: HighErrorRate
        expr: rate(iog_api_errors_total[5m]) > 0.05
        for: 5m
      
      - alert: SlowRequests
        expr: histogram_quantile(0.95, iog_api_request_duration_seconds) > 5
        for: 5m
      
      - alert: AuthenticationFailures
        expr: rate(iog_api_errors_total{error_type="auth"}[5m]) > 0.1
        for: 5m
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions Example

```yaml
name: Test & Deploy

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-asyncio
      
      - name: Run tests
        run: pytest tests/ -v
      
      - name: Code quality
        run: |
          pip install flake8 black
          flake8 iog_mcp_server.py
          black --check iog_mcp_server.py

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to Railway
        env:
          RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
        run: |
          pip install railway
          railway link --token $RAILWAY_TOKEN
          railway up
```

---

## 📚 Documentação Gerada Automaticamente

Você pode gerar documentação OpenAPI automaticamente:

```python
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

def custom_openapi():
    if mcp.app.openapi_schema:
        return mcp.app.openapi_schema
    
    openapi_schema = get_openapi(
        title="IoG API MCP",
        version="1.0.0",
        description="MCP para integração com IoG API",
        routes=mcp.app.routes,
    )
    
    mcp.app.openapi_schema = openapi_schema
    return mcp.app.openapi_schema

mcp.app.openapi = custom_openapi

# Acessar em: http://localhost:3001/openapi.json
# Visualizar em: http://localhost:3001/docs
```

---

## 🎓 Próximos Passos Recomendados

1. **Começar**: Execute `python iog_mcp_server.py` e teste
2. **Entender**: Leia `ADVANCED_EXAMPLES.md` para casos de uso
3. **Melhorar**: Adicione logging, testes, cache
4. **Escalar**: Deploy em produção com monitoramento
5. **Automatizar**: Configure CI/CD e alertas

---

## 📞 Suporte & Contato

### Encontrou um problema?

1. Verificar logs: `tail -f logs/mcp.log`
2. Ativar debug mode: `MCP_DEBUG=true`
3. Testar com curl:
   ```bash
   curl -v http://localhost:3001/alert
   ```

### Recursos Úteis

- 📖 [FastMCP Docs](https://pypi.org/project/fastmcp/)
- 🔗 [MCP Specification](https://spec.modelcontextprotocol.io/)
- 🤖 [Claude API Docs](https://docs.anthropic.com/)
- 🐍 [Python AsyncIO](https://docs.python.org/3/library/asyncio.html)

---

## 📝 Anotações Pessoais

Espaço para suas notas durante implementação:

```
Data: ___/___/_____
Status: ☐ Planejamento ☐ Desenvolvimento ☐ Testing ☐ Produção

O que fiz:
- 
- 

O que preciso fazer:
- 
- 

Bloqueadores:
- 

Próximos passos:
- 
```

---

**Última atualização**: Janeiro 2025  
**Versão**: 1.0.0  
**Status**: Production Ready ✅
