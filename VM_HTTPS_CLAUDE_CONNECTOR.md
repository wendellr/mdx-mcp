# 🐳 Deploy em VM Própria: Docker + HTTPS + Claude Connector

## 📋 Visão Geral

```
VM Própria
├─ Docker Container (iog_mcp_server.py)
├─ HTTPS/TLS (Nginx reverse proxy)
├─ DNS (seu-dominio.com)
└─ Conecta direto no Claude como Custom MCP

Resultado: Controle total, seguro, rápido ✅
```

---

## 🎯 Pré-requisitos

- [ ] VM Linux (Ubuntu 20.04+, CentOS, etc)
- [ ] Docker instalado
- [ ] Docker Compose (opcional, mas recomendado)
- [ ] Domínio próprio (ex: iog-mcp.seu-dominio.com)
- [ ] Certificado SSL (Let's Encrypt - GRÁTIS!)
- [ ] Porta 443 aberta no firewall

---

## 📊 Arquitetura

```
┌────────────────────────────────────────┐
│          Claude.ai (User)              │
│                                        │
│  Settings → Custom Connectors →        │
│  https://iog-mcp.seu-dominio.com      │
└────────────────┬─────────────────────┘
                 │ HTTPS/TLS (443)
                 │
┌────────────────▼─────────────────────┐
│       Nginx (Reverse Proxy)           │
│       ├─ HTTPS Listener: 443          │
│       ├─ Certificate: Let's Encrypt   │
│       ├─ Redirect 80 → 443            │
│       └─ Forward to: localhost:3001   │
└────────────────┬─────────────────────┘
                 │ HTTP (localhost:3001)
                 │
┌────────────────▼─────────────────────┐
│     Docker Container                  │
│     ├─ iog_mcp_server.py              │
│     ├─ FastMCP listening on 3001      │
│     ├─ 15+ tools                      │
│     └─ Environment variables (secrets)│
└────────────────────────────────────────┘
                 │
┌────────────────▼─────────────────────┐
│     IoG API (Seu servidor)            │
│     ├─ https://api.seu-servidor      │
│     └─ Autenticado com JWT            │
└────────────────────────────────────────┘
```

---

## ⚡ Passo 1: Preparar Código + Dockerfile

### 1.1 Criar estrutura

```bash
cd /opt/iog-mcp  # Ou onde preferir na VM

mkdir -p iog-mcp
cd iog-mcp

# Copiar código
cp iog_mcp_server.py .
cp requirements.txt .
cp .env.example .env

# Criar Dockerfile
cat > Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# Instalar dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código
COPY iog_mcp_server.py .

# Expor porta
EXPOSE 3001

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:3001/', timeout=5)" || exit 1

# Rodar
CMD ["python", "iog_mcp_server.py"]
EOF

# Criar docker-compose.yml
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  iog-mcp:
    build: .
    container_name: iog-mcp-server
    restart: always
    ports:
      - "127.0.0.1:3001:3001"  # Apenas localhost
    environment:
      - IOG_API_BASE_URL=${IOG_API_BASE_URL}
      - IOG_USERNAME=${IOG_USERNAME}
      - IOG_PASSWORD=${IOG_PASSWORD}
      - MCP_HOST=0.0.0.0
      - MCP_PORT=3001
    networks:
      - iog-network
    volumes:
      - ./logs:/app/logs  # Para logs persistentes (opcional)

networks:
  iog-network:
    driver: bridge
EOF

# Criar .env (SEM commitar!)
cat > .env << 'EOF'
IOG_API_BASE_URL=https://sua-api.com
IOG_USERNAME=seu_usuario
IOG_PASSWORD=sua_senha
EOF

# Verificar estrutura
tree -L 1
# .
# ├── Dockerfile
# ├── docker-compose.yml
# ├── iog_mcp_server.py
# ├── requirements.txt
# └── .env
```

### 1.2 Ajustar iog_mcp_server.py para logging

```python
# No final de iog_mcp_server.py, antes de uvicorn.run()

import logging

# Configurar logging (sem expor credenciais)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/logs/mcp.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("IoG MCP")

# No startup
logger.info("🚀 IoG MCP Server iniciando...")
logger.info(f"Host: {MCP_HOST}")
logger.info(f"Port: {MCP_PORT}")
logger.info("✅ Login bem-sucedido") if token else logger.error("❌ Login falhou")
```

---

## 🐳 Passo 2: Build e Test do Docker Localmente

### 2.1 Build da imagem

```bash
# Construir imagem
docker build -t iog-mcp:latest .

# Verificar
docker images | grep iog-mcp
# iog-mcp   latest   abc123def456   2 minutes ago   450MB
```

### 2.2 Testar container

```bash
# Rodar com docker-compose
docker-compose up -d

# Ver logs
docker-compose logs -f

# Deve mostrar:
# ✅ Login bem-sucedido
# INFO: Uvicorn running on http://0.0.0.0:3001

# Testar endpoint
curl http://localhost:3001/alert

# Parar
docker-compose down
```

### 2.3 Verificar healthcheck

```bash
docker-compose up -d
sleep 10

# Ver status
docker ps
# STATUS: Up X seconds (healthy)

# Se unhealthy, ver logs
docker-compose logs
```

---

## 🔐 Passo 3: Certificado SSL (Let's Encrypt)

### 3.1 Instalar Certbot

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y certbot python3-certbot-nginx

# CentOS/RHEL
sudo yum install -y certbot python3-certbot-nginx

# Verificar
certbot --version
```

### 3.2 Gerar certificado (Modo Standalone - RECOMENDADO)

```bash
# Parar Docker temporariamente
docker-compose down

# Gerar certificado
sudo certbot certonly --standalone \
  --preferred-challenges http \
  -d iog-mcp.seu-dominio.com \
  --email seu@email.com \
  --agree-tos \
  --non-interactive

# Certificado gerado em:
# /etc/letsencrypt/live/iog-mcp.seu-dominio.com/
# ├── cert.pem
# ├── chain.pem
# ├── fullchain.pem
# └── privkey.pem

# Verificar
sudo ls -la /etc/letsencrypt/live/iog-mcp.seu-dominio.com/
```

### 3.3 Auto-renew (Automático)

```bash
# Verificar que está configurado
sudo systemctl status certbot.timer

# Se não estiver, ativar
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer

# Testar renovação (sem renovar de verdade)
sudo certbot renew --dry-run
```

---

## 🌐 Passo 4: Nginx Reverse Proxy

### 4.1 Instalar Nginx

```bash
# Ubuntu/Debian
sudo apt-get install -y nginx

# CentOS/RHEL
sudo yum install -y nginx

# Iniciar
sudo systemctl start nginx
sudo systemctl enable nginx
```

### 4.2 Configurar Nginx

```bash
# Criar config
sudo cat > /etc/nginx/sites-available/iog-mcp << 'EOF'
# Redirect HTTP → HTTPS
server {
    listen 80;
    listen [::]:80;
    server_name iog-mcp.seu-dominio.com;
    
    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }
    
    location / {
        return 301 https://$server_name$request_uri;
    }
}

# HTTPS Server
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name iog-mcp.seu-dominio.com;
    
    # Certificado SSL
    ssl_certificate /etc/letsencrypt/live/iog-mcp.seu-dominio.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/iog-mcp.seu-dominio.com/privkey.pem;
    
    # Segurança SSL
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # HSTS
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    # Logs
    access_log /var/log/nginx/iog-mcp-access.log;
    error_log /var/log/nginx/iog-mcp-error.log;
    
    # Reverse Proxy
    location / {
        proxy_pass http://127.0.0.1:3001;
        proxy_http_version 1.1;
        
        # Headers
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeout
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        
        # Keepalive
        proxy_set_header Connection "";
        proxy_http_version 1.1;
    }
}
EOF

# Ativar site
sudo ln -s /etc/nginx/sites-available/iog-mcp /etc/nginx/sites-enabled/iog-mcp

# Remover default (opcional)
sudo rm /etc/nginx/sites-enabled/default

# Testar config
sudo nginx -t
# nginx: configuration syntax is ok
# nginx: configuration file test is successful

# Reload
sudo systemctl reload nginx
```

### 4.3 Testar acesso

```bash
# Iniciar Docker novamente
docker-compose up -d

# Aguardar startup
sleep 5

# Testar via HTTPS
curl -k https://iog-mcp.seu-dominio.com/

# Com certificado válido (sem -k)
curl https://iog-mcp.seu-dominio.com/

# Deve retornar dados (não erro)
```

---

## 🛡️ Passo 5: Segurança Extras

### 5.1 Firewall

```bash
# UFW (Ubuntu)
sudo ufw enable
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP (Let's Encrypt)
sudo ufw allow 443/tcp  # HTTPS

# Verificar
sudo ufw status
```

### 5.2 Credenciais Seguras

```bash
# NÃO usar .env em produção
# Usar variáveis de ambiente do host

# Opção 1: Systemd service
sudo cat > /etc/systemd/system/iog-mcp.env << 'EOF'
IOG_API_BASE_URL=https://sua-api.com
IOG_USERNAME=seu_usuario
IOG_PASSWORD=sua_senha
EOF

sudo chmod 600 /etc/systemd/system/iog-mcp.env
sudo chown root:root /etc/systemd/system/iog-mcp.env

# Opção 2: Arquivo .env super restritivo
chmod 600 /opt/iog-mcp/.env
chown root:root /opt/iog-mcp/.env
```

### 5.3 Rate Limiting no Nginx

```bash
# Adicionar ao bloco http em /etc/nginx/nginx.conf

http {
    # Rate limiting
    limit_req_zone $binary_remote_addr zone=iog_limit:10m rate=100r/m;
    
    # ... resto da config
}

# E no site config:
location / {
    limit_req zone=iog_limit burst=20 nodelay;
    # ... resto da config
}
```

### 5.4 Monitoramento de Logs

```bash
# Ver logs em tempo real
tail -f /var/log/nginx/iog-mcp-access.log
tail -f /var/log/nginx/iog-mcp-error.log
docker-compose logs -f

# Procurar por erros
grep ERROR docker-compose logs
grep "401\|403\|500" /var/log/nginx/iog-mcp-access.log
```

---

## 🤖 Passo 6: Conectar no Claude como Custom Connector

### 6.1 Opção A: MCP Protocol (RECOMENDADO)

Claude suporta MCP nativo! Você pode:

```
1. Ir em: claude.ai/settings
2. Connected applications → Custom Connectors
3. New Connector
4. Preencher:
   - Name: IoG API
   - Description: Energy monitoring API connector
   - URL: https://iog-mcp.seu-dominio.com
   - Type: MCP Server (HTTP)
5. Connect
```

### 6.2 Opção B: OpenAI-Compatible API (Se quiser integrar em app)

```python
# client.py para usar em seu app Python
import httpx
import json
from typing import Any

class IogMCPClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = httpx.Client(verify=False)  # Aceita auto-signed certs
    
    async def call_tool(self, tool_name: str, **kwargs) -> dict:
        """Chamar uma ferramenta do MCP"""
        response = await self.client.post(
            f"{self.base_url}/tools/{tool_name}",
            json=kwargs,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    
    async def list_alerts(self, page: int = 1, page_size: int = 50):
        return await self.call_tool("list_alerts", page=page, page_size=page_size)
    
    async def get_energy_balance(self, transformer_id: str, start_date: str, end_date: str):
        return await self.call_tool(
            "get_energy_balance",
            transformer_id=transformer_id,
            start_date=start_date,
            end_date=end_date
        )

# Uso
client = IogMCPClient("https://iog-mcp.seu-dominio.com")
alerts = await client.list_alerts()
```

---

## 🧪 Passo 7: Testes de Validação

### 7.1 Teste de Conectividade

```bash
# 1. DNS resolve?
nslookup iog-mcp.seu-dominio.com
# Deve retornar seu IP

# 2. Porta 443 aberta?
nc -zv iog-mcp.seu-dominio.com 443
# Connection successful

# 3. SSL válido?
openssl s_client -connect iog-mcp.seu-dominio.com:443 -servername iog-mcp.seu-dominio.com
# Verificar: "Verify return code: 0 (ok)"

# 4. Nginx respondendo?
curl -v https://iog-mcp.seu-dominio.com/
# HTTP/2 200 ou 301 (redirect)

# 5. Container saudável?
docker-compose ps
# STATUS: Up X minutes (healthy)
```

### 7.2 Teste de Funcionalidade

```bash
# Listar alertas
curl -s https://iog-mcp.seu-dominio.com/tools/list_alerts | jq .

# Criar alerta
curl -X POST https://iog-mcp.seu-dominio.com/tools/create_alert \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Alert",
    "description": "Test",
    "alert_type": "Test"
  }' | jq .

# Testar balanço
curl -X POST https://iog-mcp.seu-dominio.com/tools/get_energy_balance \
  -H "Content-Type: application/json" \
  -d '{
    "transformer_id": "TEST-001",
    "start_date": "2024-01-01",
    "end_date": "2024-01-31"
  }' | jq .
```

### 7.3 Teste no Claude

```
Abrir Claude.ai
Ir em Settings → Connected applications
Clicar em seu connector (IoG API)

No chat, tentar:
"Me liste os últimos 5 alertas"
"Qual é o balanço de energia de janeiro?"
"Detecte variações abruptas"

Claude deve conseguir acessar!
```

---

## 📋 Passo 8: Manutenção e Monitoring

### 8.1 Monitoramento Automático

```bash
# Criar script de health check
cat > /usr/local/bin/check-iog-mcp.sh << 'EOF'
#!/bin/bash

# Verificar container
docker-compose -f /opt/iog-mcp/docker-compose.yml ps | grep -q "healthy"
if [ $? -ne 0 ]; then
    echo "Container unhealthy! Restarting..."
    docker-compose -f /opt/iog-mcp/docker-compose.yml restart
fi

# Verificar HTTPS
curl -f https://iog-mcp.seu-dominio.com/ > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "HTTPS endpoint down! Alert!"
    # Enviar email, Slack, etc
fi

# Verificar SSL cert (expira em 30 dias)
certbot certificates | grep -q "VALID"
if [ $? -ne 0 ]; then
    echo "SSL certificate issues!"
fi
EOF

chmod +x /usr/local/bin/check-iog-mcp.sh

# Adicionar ao crontab (rodar a cada hora)
crontab -e
# @hourly /usr/local/bin/check-iog-mcp.sh
```

### 8.2 Logs Persistentes

```bash
# Criar pasta
mkdir -p /opt/iog-mcp/logs
chmod 755 /opt/iog-mcp/logs

# Docker-compose já mapeia volumes
# Logs aparecem em: /opt/iog-mcp/logs/

# Rotação de logs
cat > /etc/logrotate.d/iog-mcp << 'EOF'
/opt/iog-mcp/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 0644 root root
}
EOF
```

### 8.3 Updates

```bash
# Quando tiver novo código:
cd /opt/iog-mcp
git pull origin main  # Se usar Git

# Rebuildar imagem
docker-compose build --no-cache

# Reiniciar
docker-compose up -d --force-recreate

# Verificar
docker-compose logs
```

---

## 📋 Checklist Final

### Setup Inicial
- [ ] VM preparada (Linux, Docker, Nginx)
- [ ] Código copiado
- [ ] Dockerfile criado e testado
- [ ] Docker-compose rodando localmente
- [ ] Healthcheck passando

### HTTPS/Segurança
- [ ] Domínio configurado
- [ ] Let's Encrypt certificado gerado
- [ ] Certbot auto-renew ativado
- [ ] Nginx reverse proxy configurado
- [ ] HTTPS respondendo corretamente
- [ ] Firewall aberto (80, 443)
- [ ] SSL rating A+ no ssllabs.com

### Credenciais
- [ ] .env não commitado
- [ ] Variáveis adicionadas via systemd ou secrets
- [ ] Permissões restritas (600)
- [ ] Logs não expõem credenciais
- [ ] Senha rotacionada

### Testes
- [ ] DNS resolve corretamente
- [ ] SSL válido (openssl test)
- [ ] Endpoints respondendo
- [ ] Docker healthcheck OK
- [ ] Claude consegue conectar
- [ ] Ferramentas funcionam no Claude

### Monitoramento
- [ ] Health check script ativado
- [ ] Logs persistindo
- [ ] Logrotate configurado
- [ ] Alertas configurados (se necessário)
- [ ] Backup de secrets configurado

---

## 🚨 Troubleshooting

### ❌ "Connection refused"
```
Causa: Docker container não rodando
Solução:
  docker-compose logs
  docker-compose restart
```

### ❌ "SSL certificate problem"
```
Causa: Certificado expirado/inválido
Solução:
  certbot certificates
  sudo certbot renew
  sudo systemctl reload nginx
```

### ❌ "401 Unauthorized"
```
Causa: Credenciais erradas
Solução:
  Verificar .env (ou variáveis systemd)
  Testar manualmente no painel Nginx
  docker-compose logs | grep "401"
```

### ❌ "Claude não consegue conectar"
```
Causa: URL incorreta ou sem HTTPS
Solução:
  Verificar URL em Settings → Connectors
  Deve ser: https://iog-mcp.seu-dominio.com
  Testar com curl primeiro
```

---

## 🎯 Resultado Final

```
✅ Servidor MCP rodando em VM própria
✅ HTTPS seguro (Let's Encrypt)
✅ Domínio próprio
✅ Docker com auto-restart
✅ Logs persistentes
✅ Health checks automáticos
✅ Claude conectado e funcionando
✅ Controle total, sem dependências externas
```

---

## 📚 Comandos Rápidos de Referência

```bash
# Build
docker-compose build

# Rodar
docker-compose up -d

# Parar
docker-compose down

# Logs
docker-compose logs -f

# Restart
docker-compose restart

# Status
docker-compose ps

# Reload Nginx
sudo systemctl reload nginx

# Ver certificado
certbot certificates

# Renovar certificado
sudo certbot renew

# Verificar HTTPS
curl -v https://iog-mcp.seu-dominio.com/
```

---

**Criado:** Janeiro 2025  
**Versão:** 1.0  
**Status:** Production Ready ✅
