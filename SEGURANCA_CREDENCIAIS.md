# 🔐 SEGURANÇA: Protegendo Credenciais em Produção

## ❌ O QUE NÃO FAZER

### ❌ ERRO 1: Commitar `.env` no Git
```bash
# NUNCA FAÇA ISSO!
git add .env
git commit -m "Added credentials"
git push origin main

# ☠️ RESULTADO: Credenciais expostas publicamente no GitHub
```

### ❌ ERRO 2: Deixar `.env` no servidor
```bash
# NUNCA FAÇA ISSO!
scp .env user@production-server:/app/.env
# Servidor invadido → credenciais comprometidas
```

### ❌ ERRO 3: Colocar senhas no código
```python
# NUNCA FAÇA ISSO!
IOG_PASSWORD = "senha123"  # Visível no código

api_client = IogAPIClient(
    username="user",
    password="senhaSecreta"  # EXPOSTA!
)
```

### ❌ ERRO 4: Logar credenciais
```python
# NUNCA FAÇA ISSO!
logger.info(f"Conectando com: {username}:{password}")
# Credenciais aparecem nos logs!
```

---

## ✅ O QUE FAZER: 3 Níveis de Segurança

## 🥇 Nível 1: Desenvolvimento Local (Arquivo `.env`)

**Situação:** Só você, máquina local, sem internet  
**Segurança:** Baixa (OK para dev)  
**Implementação:**

```bash
# 1. Criar .env (NUNCA commitar)
cp .env.example .env
nano .env

# 2. Adicionar ao .gitignore
echo ".env" >> .gitignore
echo ".env.local" >> .gitignore
echo ".env.*.local" >> .gitignore

# 3. Verificar que está ignorado
git status  # .env NÃO deve aparecer

# 4. Arquivo .env.example (SEM credenciais)
IOG_API_BASE_URL=https://seu-servidor.com/api
IOG_USERNAME=seu_usuario_aqui
IOG_PASSWORD=sua_senha_aqui
MCP_HOST=0.0.0.0
MCP_PORT=3001
```

**Como funciona:**
```python
# iog_mcp_server.py
from dotenv import load_dotenv
import os

load_dotenv()  # Carrega de .env local

username = os.getenv("IOG_USERNAME")
password = os.getenv("IOG_PASSWORD")
```

---

## 🥈 Nível 2: Deploy em Plataforma (Railway/Render)

**Situação:** Servidor público, credenciais precisam estar lá  
**Segurança:** Média-Alta  
**Implementação:** Use **Environment Variables** do serviço, NÃO `.env`

### Railway.app

```bash
# 1. NÃO subir .env
echo ".env" >> .gitignore

# 2. Copiar requirements.txt
pip freeze > requirements.txt

# 3. Criar Procfile (sem credenciais)
echo "web: python iog_mcp_server.py" > Procfile

# 4. Git push (SEM .env)
git push origin main

# 5. ADICIONAR VARIÁVEIS NO RAILWAY DASHBOARD
# Project → Settings → Variables
# OU via CLI:

railway env set IOG_API_BASE_URL https://seu-servidor.com/api
railway env set IOG_USERNAME seu_usuario
railway env set IOG_PASSWORD sua_senha
railway env set MCP_HOST 0.0.0.0
railway env set MCP_PORT 3001
```

**Verificar que está seguro:**
```bash
# Ver variáveis (sem mostrar valores cheios)
railway env list

# Logs NÃO mostram variáveis
railway logs | grep -v "IOG_PASSWORD"
```

### Render.com

```bash
# 1. No dashboard: Environment → Add Secret
# KEY: IOG_API_BASE_URL
# VALUE: https://seu-servidor.com/api

# 2. Repeat para cada variável
# IOG_USERNAME=seu_usuario
# IOG_PASSWORD=sua_senha

# 3. Code funciona igual
# os.getenv("IOG_PASSWORD") → obtém do Render secrets
```

### Heroku

```bash
# 1. Via CLI
heroku login
heroku create seu-app-name
heroku config:set IOG_API_BASE_URL=https://seu-servidor.com/api
heroku config:set IOG_USERNAME=seu_usuario
heroku config:set IOG_PASSWORD=sua_senha

# 2. Verificar
heroku config

# 3. Ver logs (credenciais ocultas)
heroku logs --tail
```

---

## 🥉 Nível 3: Enterprise (AWS Secrets Manager / HashiCorp Vault)

**Situação:** Grande empresa, múltiplos servidores, compliance  
**Segurança:** Muito Alta  
**Implementação:** Secrets Manager externo

### AWS Secrets Manager (RECOMENDADO)

```python
# requirements.txt
boto3>=1.26.0
```

```python
# iog_mcp_server.py
import boto3
import json
import os

def get_secret(secret_name: str, region_name: str = "us-east-1"):
    """
    Obter credenciais do AWS Secrets Manager
    """
    session = boto3.session.Session()
    client = session.client(
        service_name='secretsmanager',
        region_name=region_name
    )
    
    try:
        response = client.get_secret_value(SecretId=secret_name)
        
        if 'SecretString' in response:
            secret = json.loads(response['SecretString'])
            return secret
        else:
            return response['SecretBinary']
    
    except Exception as e:
        print(f"❌ Erro ao obter secret: {e}")
        raise

# Usar no startup
secret = get_secret("iog-api-credentials")

API_BASE_URL = secret.get("api_base_url")
API_USERNAME = secret.get("username")
API_PASSWORD = secret.get("password")

class IogAPIClient:
    def __init__(self):
        self.username = API_USERNAME
        self.password = API_PASSWORD
        self.base_url = API_BASE_URL
        # ... resto do código
```

**Setup no AWS:**

```bash
# 1. AWS Console → Secrets Manager → Create secret
# Name: iog-api-credentials
# Secret type: Other type of secret

# 2. Key-value pairs:
# api_base_url: https://seu-servidor.com/api
# username: seu_usuario
# password: sua_senha

# 3. Copiar ARN da secret
# arn:aws:secretsmanager:us-east-1:123456:secret:iog-api-credentials

# 4. Criar IAM policy para acesso
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue"
      ],
      "Resource": "arn:aws:secretsmanager:us-east-1:123456:secret:iog-api-credentials*"
    }
  ]
}

# 5. Anexar policy ao role do servidor
```

### HashiCorp Vault (Para Kubernetes)

```python
# requirements.txt
hvac>=1.1.0
```

```python
import hvac

def get_secret_from_vault():
    """Obter credenciais do Vault"""
    client = hvac.Client(
        url='https://vault.seu-servidor.com',
        token=os.getenv('VAULT_TOKEN')
    )
    
    secret = client.secrets.kv.read_secret_version(
        path='iog-api'
    )
    
    return secret['data']['data']

# Usar
credentials = get_secret_from_vault()
API_USERNAME = credentials['username']
API_PASSWORD = credentials['password']
```

---

## 🔄 Fluxo Seguro Completo

```
┌─────────────────────────────────────────────────────────┐
│ 1️⃣  DESENVOLVIMENTO LOCAL                              │
├─────────────────────────────────────────────────────────┤
│ .env (LOCAL ONLY)                                       │
│ ├─ IOG_USERNAME = meu_usuario                           │
│ ├─ IOG_PASSWORD = minha_senha                           │
│ └─ .gitignore → exclui .env                             │
│                                                         │
│ ✅ Arquivo nunca é commitado                            │
│ ✅ Credenciais ficam na máquina                         │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│ 2️⃣  COMMIT NO GIT                                       │
├─────────────────────────────────────────────────────────┤
│ Git Repository                                          │
│ ├─ iog_mcp_server.py                                    │
│ ├─ requirements.txt                                     │
│ ├─ .env.example (SEM credenciais)                       │
│ └─ .gitignore (com .env)                                │
│                                                         │
│ ✅ Código público, credenciais PRIVADAS                │
│ ✅ Qualquer um pode ver código                          │
│ ❌ Credenciais NUNCA são expostas                       │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│ 3️⃣  DEPLOY EM PRODUÇÃO                                 │
├─────────────────────────────────────────────────────────┤
│ Railway/Render Dashboard                                │
│ ├─ Environment Variables (Secrets)                      │
│ ├─ IOG_API_BASE_URL = ****                              │
│ ├─ IOG_USERNAME = ****                                  │
│ └─ IOG_PASSWORD = ****                                  │
│                                                         │
│ ✅ Credenciais em Secrets Manager                       │
│ ✅ Não visíveis nos logs                                │
│ ✅ Criptografadas em trânsito e repouso               │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│ 4️⃣  CÓDIGO EM RUNTIME                                  │
├─────────────────────────────────────────────────────────┤
│ import os                                               │
│ from dotenv import load_dotenv                          │
│                                                         │
│ load_dotenv()  # Carrega variáveis                      │
│ username = os.getenv("IOG_USERNAME")  # ← De .env      │
│                                     # ou Secrets        │
│ ✅ Credenciais obtidas de forma segura                 │
│ ❌ NUNCA hardcoded                                      │
└─────────────────────────────────────────────────────────┘
```

---

## 🛡️ Práticas de Segurança Extras

### 1. Rotação de Credenciais

```bash
# A cada 90 dias, mudar senha

# 1. Mudar senha na API IoG
# 2. Atualizar secret no AWS/Railway
# 3. Reiniciar servidor

# Automático com AWS Lambda:
# Trigger a cada 90 dias → muda senha automaticamente
```

### 2. Audit Logging

```python
import logging
from datetime import datetime

# NÃO registrar credenciais
logger.info(f"Login attempt at {datetime.now()}")  # ✅ OK
logger.info(f"Login with {password}")              # ❌ NUNCA

# Registrar sem valores sensíveis
logger.info(f"Authentication: {'SUCCESS' if token else 'FAILED'}")
```

### 3. Monitoramento de Acesso

```python
# Registrar acessos sem expor dados
import json

def log_access(tool_name: str, status: str):
    """Log sem credenciais"""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "tool": tool_name,
        "status": status,
        # NÃO incluir credenciais
    }
    logger.info(json.dumps(log_entry))
```

### 4. Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@mcp.tool()
@limiter.limit("100/minute")
async def list_alerts():
    """Previne brute force"""
    pass
```

### 5. HTTPS/TLS Obrigatório

```python
# Railway/Render configuram automaticamente
# Mas se usar servidor próprio:

import ssl
from fastapi import FastAPI

app = FastAPI()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=443,
        ssl_keyfile="/etc/ssl/private/key.pem",
        ssl_certfile="/etc/ssl/certs/cert.pem"
    )
```

---

## 📋 Checklist de Segurança

### ✅ Desenvolvimento
- [ ] `.env` criado do `.env.example`
- [ ] `.env` adicionado ao `.gitignore`
- [ ] Credenciais NUNCA hardcoded
- [ ] Código usa `os.getenv()` para variáveis
- [ ] Testes locais funcionam

### ✅ Git/GitHub
- [ ] `.gitignore` contém `.env`
- [ ] Histórico não contém credenciais
- [ ] Nenhum arquivo `.env` commitado
- [ ] `.env.example` sem senhas reais
- [ ] GitHub token (se usar) em secret

### ✅ Deployment
- [ ] `requirements.txt` gerado
- [ ] `Procfile` criado
- [ ] Variáveis adicionadas ao platform secrets
- [ ] Nenhum `.env` enviado ao servidor
- [ ] HTTPS/TLS ativado

### ✅ Produção
- [ ] Monitoramento de acessos
- [ ] Logging sem credenciais
- [ ] Rate limiting ativado
- [ ] Credenciais rotacionadas (a cada 90 dias)
- [ ] Backup de secrets configurado

---

## ⚠️ O Que Acontece Se Credenciais Vazarem

### Cenário 1: Credencial no Git Público
```
❌ GitHub detecta credencial
❌ Pessoa com acesso usa credencial
❌ Faz requisições maliciosas à sua API IoG
❌ Consome seus recursos/quota
❌ Acessa dados sensíveis de energia

SOLUÇÃO:
1. Trocar senha imediatamente
2. Fazer git filter-branch (remover do histórico)
3. Rodar github secret scan
4. Avisar equipe IoG
```

### Cenário 2: Secret do Railway Comprometido
```
❌ Alguém acessa dashboard Railroad (ex: phishing)
❌ Copia credencial
❌ Usa para acessar sua API

SOLUÇÃO:
1. Trocar senha no AWS Secrets Manager
2. Railway automaticamente usa nova senha
3. Ativar 2FA no Railway
4. Revogar tokens antigos
```

### Cenário 3: Servidor Invadido
```
❌ Hacker acessa servidor
❌ Lê variáveis de ambiente
❌ Usa credencial para acessar API IoG

SOLUÇÃO:
1. Trocar password imediatamente
2. Reiniciar servidor
3. Atualizar secrets
4. Investigar o que foi acessado
5. Notificar equipe IoG
```

---

## 🔍 Como Verificar Se Está Seguro

### Test 1: Git não contém `.env`
```bash
git log --all --full-history -- '.env'
# Deve retornar nada (vazio)

git show HEAD:.env
# Deve falhar com "not found"
```

### Test 2: `.gitignore` está correto
```bash
cat .gitignore | grep "\.env"
# Deve aparecer .env ou *.env
```

### Test 3: Código não tem senha hardcoded
```bash
grep -r "password\|senha\|pwd" --include="*.py" .
# Não deve retornar senhas reais, só variáveis
```

### Test 4: Variáveis estão configuradas em produção
```bash
# Railway
railway env list | grep IOG_

# Heroku
heroku config | grep IOG_

# Render
# Verificar no dashboard
```

### Test 5: Logs não expõem credenciais
```bash
# Railway
railway logs | grep -i "password\|token"
# Não deve mostrar valores reais

# Heroku
heroku logs --tail | grep -i "password"
# Não deve mostrar valores reais
```

---

## 🎯 Resumo das 3 Camadas

| Camada | Onde | Método | Segurança |
|--------|------|--------|-----------|
| **Dev** | Máquina local | `.env` (gitignored) | ⭐⭐ |
| **Staging** | Railway/Render | Environment Variables | ⭐⭐⭐ |
| **Production** | AWS/Enterprise | Secrets Manager | ⭐⭐⭐⭐ |

---

## 📚 Recursos Adicionais

- [OWASP: Secrets Management](https://owasp.org/www-community/Sensitive_Data_Exposure)
- [Railway: Environment Variables](https://docs.railway.app/deploy/environmentVariables)
- [AWS Secrets Manager](https://docs.aws.amazon.com/secretsmanager/)
- [HashiCorp Vault](https://www.vaultproject.io/docs)
- [GitHub Security: Secret Scanning](https://docs.github.com/en/code-security/secret-scanning)

---

## 🚨 Regra de Ouro

```
┌──────────────────────────────────────────────────────┐
│                                                      │
│  NUNCA COMMITAR CREDENCIAIS NO GIT                  │
│  NUNCA EXPOR .env EM SERVIDOR PÚBLICO               │
│  SEMPRE USAR SECRETS MANAGER EM PRODUÇÃO            │
│  SEMPRE ROTACIONAR CREDENCIAIS REGULARMENTE         │
│                                                      │
└──────────────────────────────────────────────────────┘
```

---

**Criado:** Janeiro 2025  
**Status:** Essential Security Guide ⚠️  
**Atualizado:** Sempre que necessário
