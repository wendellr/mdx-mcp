# 🔐 PRÁTICA: Deploy Seguro no Railway - Passo a Passo

## 🎯 Objetivo
Deploy seu MCP no Railway **SEM EXPOR** credenciais no GitHub

---

## 📋 Pré-requisitos

- Código: `iog_mcp_server.py`
- Conta Railway: [railway.app](https://railway.app)
- Git instalado
- Railway CLI: `pip install railway`

---

## ⚡ Passo 1: Preparar Repositório (LOCAL)

### 1.1 Clonar ou criar repo

```bash
# Se já tem:
cd seu-projeto-iog-mcp

# Se vai criar novo:
mkdir iog-mcp-production
cd iog-mcp-production
git init
```

### 1.2 Copiar arquivos

```bash
# Copiar código
cp /path/iog_mcp_server.py .

# Copiar template (SEM credenciais)
cp /path/.env.example .

# Estrutura final:
ls -la
# .env.example           ← TEMPLATE (SEM senhas)
# iog_mcp_server.py      ← CÓDIGO
# (não há .env aqui!)
```

### 1.3 Gerar requirements.txt

```bash
# Criar venv (se não tiver)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# Instalar dependências
pip install fastmcp httpx python-dotenv uvicorn

# Gerar requirements
pip freeze > requirements.txt

# Verificar
cat requirements.txt
# fastmcp==0.1.0
# httpx==0.24.0
# python-dotenv==1.0.0
# uvicorn==0.23.2
```

### 1.4 Criar Procfile

```bash
# Procfile (sem extensão)
cat > Procfile << 'EOF'
web: python iog_mcp_server.py
EOF

# Verificar
cat Procfile
# web: python iog_mcp_server.py
```

### 1.5 Criar runtime.txt (opcional)

```bash
cat > runtime.txt << 'EOF'
python-3.11.0
EOF
```

### 1.6 Configurar .gitignore

```bash
# Ver o que tem
cat .gitignore

# Adicionar se não tiver:
echo ".env" >> .gitignore
echo ".env.local" >> .gitignore
echo "venv/" >> .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore

# Verificar
cat .gitignore
```

### 1.7 Verificar que .env NÃO será commitado

```bash
git status

# Deve mostrar:
# .env.example          ← Pode commitar (SEM senhas)
# iog_mcp_server.py     ← Pode commitar
# requirements.txt      ← Pode commitar
# runtime.txt          ← Pode commitar
# Procfile             ← Pode commitar
# 
# .env                 ← NUNCA deve aparecer aqui!
# venv/                ← NUNCA deve aparecer aqui!
```

---

## 📤 Passo 2: Fazer Commit e Push (GIT)

### 2.1 Primeiro commit

```bash
git add .
git status  # Verificar lista

# Committar
git commit -m "Initial commit: IoG MCP Server

- Add iog_mcp_server.py with 15+ tools
- Add requirements.txt
- Add Procfile for Railway
- Add .env.example template (no credentials)
- Add .gitignore to exclude .env"
```

### 2.2 Criar repo no GitHub (OPCIONAL)

```bash
# Se quiser usar GitHub:
# 1. Ir em github.com/new
# 2. Criar repo "iog-mcp-production"
# 3. Copiar URL HTTPS

git remote add origin https://github.com/seu-user/iog-mcp-production.git
git branch -M main
git push -u origin main

# Verificar no GitHub
# ✅ Deve ter código
# ❌ NÃO deve ter .env
```

### 2.3 Verificar Git não contém .env

```bash
# Verificar histórico
git log --all -- .env
# Deve retornar nada

# Verificar HEAD
git show HEAD:.env 2>/dev/null
# Deve dar erro: "not found"

# Verificar se .gitignore está commitado
git show HEAD:.gitignore | grep "\.env"
# Deve mostrar: .env
```

---

## 🚀 Passo 3: Deploy no Railway

### 3.1 Logar no Railway

```bash
# Instalar CLI
pip install railway

# Logar
railway login
# Abre navegador, autoriza
```

### 3.2 Conectar projeto local

```bash
# Estar na pasta do projeto
pwd  # Deve ser /caminho/iog-mcp-production

# Fazer link com Railway
railway link
# Escolher: [Create new project]
# Nome: iog-mcp-production
```

### 3.3 Deploy

```bash
# Fazer push para Railway
railway up

# Aguardar build...
# ✅ Build success
# ✅ Server running

# Pegar URL
railway env RAILWAY_STATIC_URL
# Algo como: https://iog-mcp-prod-abc123.railway.app
```

### 3.4 Verificar logs

```bash
# Ver logs ao vivo
railway logs --follow

# Procurar por erros
railway logs | grep ERROR

# Procurar por "Login"
railway logs | grep "Login"
# Deve mostrar: "Login bem-sucedido" (OU erro se não tiver credenciais)
```

---

## 🔐 Passo 4: Adicionar Credenciais Seguramente (RAILWAY)

### 4.1 Método 1: Via CLI (Recomendado)

```bash
# Adicionar variáveis UMA POR UMA
railway env set IOG_API_BASE_URL https://seu-servidor.com/api
# Digite a URL, Enter

railway env set IOG_USERNAME seu_usuario_real
# Digite usuário, Enter

railway env set IOG_PASSWORD sua_senha_real
# Digite senha, Enter

railway env set MCP_HOST 0.0.0.0
railway env set MCP_PORT 3001
```

### 4.2 Método 2: Via Dashboard

```
1. Abrir: https://railway.app
2. Fazer login
3. Selecionar projeto: iog-mcp-production
4. Ir em: Variables
5. Clique em: + New Variable
6. Adicionar:
   KEY: IOG_API_BASE_URL
   VALUE: https://seu-servidor.com/api
   [Add]

7. Repeat para:
   IOG_USERNAME: seu_usuario
   IOG_PASSWORD: sua_senha
   MCP_HOST: 0.0.0.0
   MCP_PORT: 3001
```

### 4.3 Verificar que foi salvo

```bash
# Listar variáveis (sem mostrar valores completos)
railway env list

# Output:
# IOG_API_BASE_URL=https://seu-****
# IOG_USERNAME=seu_****
# IOG_PASSWORD=sua_****
# MCP_HOST=0.0.0.0
# MCP_PORT=3001
```

### 4.4 Reiniciar server com novas variáveis

```bash
# O servidor deve reiniciar automaticamente
# Mas se não reiniciar:

railway env trigger

# OU via dashboard:
# 1. Deploy → Select latest deployment
# 2. Click "Redeploy"
```

### 4.5 Verificar que funciona

```bash
# Testar servidor
curl https://iog-mcp-prod-abc123.railway.app/

# Deve retornar algo (não erro 500)

# Ver logs
railway logs | tail -20
# Procurar por: "✅ Login bem-sucedido"
```

---

## ✅ Passo 5: Validar Segurança

### 5.1 GitHub não tem credenciais

```bash
# Local
git show HEAD | grep -i "password\|senha"
# Não deve mostrar nada

# Online (se estiver no GitHub)
# Ir em: github.com/seu-user/iog-mcp-production
# Code search: `password`
# Não deve achar nada com valor real
```

### 5.2 Railway não expõe credenciais nos logs

```bash
railway logs | grep "IOG_PASSWORD"
# Não deve mostrar valor real, só "****"

railway logs | grep "password"
# Não deve mostrar valor real
```

### 5.3 Servidor funciona

```bash
# Testar endpoint
curl https://seu-url.railway.app/alert

# Deve retornar:
# {"success": true, "data": [...]}
# OU
# {"error": "..."}

# MAS NUNCA credenciais
```

### 5.4 Claude consegue acessar

```
1. Abrir: claude.ai/settings
2. Connected applications → Add MCP
3. URL: https://seu-url.railway.app
4. Name: IoG API
5. Connect

6. No chat:
   "Me liste 3 alertas"
   
7. Claude deve conseguir chamar!
```

---

## 🔄 Fluxo de Atualização Futura

Quando precisar atualizar código:

```bash
# 1. Fazer mudança local
nano iog_mcp_server.py
# ... fazer alterações ...

# 2. Testar localmente
python iog_mcp_server.py
# ✅ Funciona

# 3. Commit
git add .
git commit -m "Fix: melhor erro handling"

# 4. Push para Railway
railway up

# 5. Verificar novo deploy
railway logs --follow
```

Credenciais **NÃO** precisam ser refeitas porque estão no Railway!

---

## ⚠️ O que NÃO FAZER

### ❌ Adicionar .env manualmente ao servidor

```bash
# NUNCA:
scp .env user@railway:/app/.env

# NUNCA:
railway env set .env < .env_file
```

### ❌ Hardcoded credenciais no código

```python
# NUNCA:
api_password = "senha123"

# NUNCA:
client = IogAPIClient(
    username="seu_user",
    password="sua_senha"
)
```

### ❌ Commitar .env

```bash
# NUNCA:
git add .env
git commit -m "Add credentials"

# NUNCA:
echo ".env" >> .gitkeep  # Isso força o commit!
```

### ❌ Mostrar credenciais em logs

```python
# NUNCA:
logger.info(f"Conectado com {password}")

# ✅ FAZER:
logger.info("Conectado com sucesso")
```

---

## 🧪 Teste Final: Tudo Seguro?

Execute este script:

```bash
#!/bin/bash

echo "🔍 Verificando Segurança..."

# 1. Git não contém .env
if git show HEAD:.env 2>/dev/null; then
    echo "❌ ERRO: .env está no Git!"
    exit 1
else
    echo "✅ .env não está no Git"
fi

# 2. .gitignore contém .env
if grep "\.env" .gitignore; then
    echo "✅ .env está no .gitignore"
else
    echo "❌ ERRO: .env não está no .gitignore"
    exit 1
fi

# 3. Código não tem credenciais hardcoded
if grep -r "password\|senha\|=\s*['\"]" iog_mcp_server.py | grep -v "os.getenv"; then
    echo "❌ ERRO: Credenciais hardcoded encontradas"
    exit 1
else
    echo "✅ Sem credenciais hardcoded"
fi

# 4. Railway tem variáveis
if railway env list | grep IOG_; then
    echo "✅ Variáveis no Railway configuradas"
else
    echo "❌ ERRO: Variáveis não no Railway"
    exit 1
fi

echo ""
echo "✅ TUDO SEGURO!"
```

---

## 📋 Checklist Final

- [ ] `.env` criado localmente (não commitado)
- [ ] `.env.example` criado (sem senhas)
- [ ] `.gitignore` contém `.env`
- [ ] `git status` não mostra `.env`
- [ ] `requirements.txt` gerado
- [ ] `Procfile` criado
- [ ] Código commitado no Git
- [ ] `railway link` feito
- [ ] `railway up` realizado com sucesso
- [ ] Variáveis adicionadas no Railway (via CLI ou dashboard)
- [ ] Servidor respondendo em: `https://seu-url.railway.app`
- [ ] Logs mostram: "✅ Login bem-sucedido"
- [ ] Claude consegue acessar MCP
- [ ] GitHub não contém credenciais

---

## 🎯 Resultado Final

✅ **Código público no GitHub** (qualquer um pode ver)  
✅ **Credenciais privadas no Railway** (só você acessa)  
✅ **Servidor rodando 24/7**  
✅ **Claude conectado e funcionando**  
✅ **Totalmente seguro**

---

## 📞 Troubleshooting

### ❌ "Login failed" nos logs

```
Causa: Credenciais erradas no Railway
Solução:
  1. Verificar username/password em .env local
  2. Atualizar no Railway: railway env set IOG_PASSWORD nova_senha
  3. Reiniciar: railway env trigger
```

### ❌ "Connection refused"

```
Causa: Servidor não está rodando
Solução:
  1. Ver logs: railway logs --follow
  2. Procurar por erro em iog_mcp_server.py
  3. Redeploiar: railway up
```

### ❌ "Module not found"

```
Causa: requirements.txt incompleto
Solução:
  1. Atualizar: pip freeze > requirements.txt
  2. Fazer commit: git add requirements.txt && git commit -m "update"
  3. Fazer push: railway up
```

---

**Criado:** Janeiro 2025  
**Versão:** 1.0  
**Status:** Pronto para Produção ✅
