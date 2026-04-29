"""
🚀 Servidor MCP FastMCP para IoG API
Execução: python main.py
"""

from fastmcp import FastMCP
import httpx
import os
from dotenv import load_dotenv
import json
from datetime import datetime
from typing import Optional

load_dotenv()

# ============================================================
# ⚙️ CONFIGURAÇÃO
# ============================================================

API_BASE_URL = os.getenv("IOG_API_BASE_URL", "https://api.iog.com")
API_USERNAME = os.getenv("IOG_USERNAME")
API_PASSWORD = os.getenv("IOG_PASSWORD")

mcp = FastMCP("IoG API", "1.0.0")

# ============================================================
# 🔐 CLIENTE API COM AUTENTICAÇÃO
# ============================================================

class IogAPIClient:
    def __init__(self):
        self.base_url = API_BASE_URL
        self.username = API_USERNAME
        self.password = API_PASSWORD
        self.token = None
        self.token_expires = None
    
    async def login(self) -> bool:
        """Autenticar e obter JWT token"""
        try:
            async with httpx.AsyncClient() as client:
                # Ajuste o endpoint conforme sua API real
                response = await client.post(
                    f"{self.base_url}/auth/login",
                    json={"username": self.username, "password": self.password},
                    timeout=10
                )
                response.raise_for_status()
                data = response.json()
                
                # Diferentes APIs retornam token de formas diferentes
                # Ajuste conforme sua realidade
                self.token = data.get("token") or data.get("access_token") or data.get("jwt")
                self.token_expires = datetime.now()
                
                print(f"✅ [IoG API] Login bem-sucedido. Token obtido.")
                return True
        except Exception as e:
            print(f"❌ [IoG API] Erro ao fazer login: {str(e)}")
            return False
    
    async def get_headers(self) -> dict:
        """Retorna headers com autenticação JWT"""
        if not self.token:
            await self.login()
        
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    async def request(
        self,
        method: str,
        endpoint: str,
        params: dict = None,
        json_data: dict = None,
        **kwargs
    ) -> dict:
        """
        Fazer requisição autenticada com tratamento de erro
        
        Args:
            method: GET, POST, PUT, DELETE, PATCH
            endpoint: Ex: "/alert" ou "/balance/get-by-date-time"
            params: Query parameters
            json_data: JSON body
        
        Returns:
            Response JSON ou erro
        """
        try:
            headers = await self.get_headers()
            url = f"{self.base_url}{endpoint}"
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.request(
                    method,
                    url,
                    headers=headers,
                    params=params,
                    json=json_data,
                    **kwargs
                )
                
                # Handle different response codes
                if response.status_code == 204:  # No Content
                    return {"success": True, "message": "Operation completed"}
                
                response.raise_for_status()
                
                try:
                    return response.json()
                except:
                    return {"success": True, "message": response.text}
        
        except httpx.HTTPError as e:
            return {
                "error": True,
                "message": f"API Error: {str(e)}",
                "status_code": getattr(e.response, "status_code", None)
            }
        except Exception as e:
            return {
                "error": True,
                "message": f"Unexpected error: {str(e)}"
            }

# Global instance
api = IogAPIClient()

# ============================================================
# 📌 FERRAMENTAS (Tools) - Integração com Claude
# ============================================================

# ─────────────────────────────────────────────────────────
# 🚨 ALERTAS
# ─────────────────────────────────────────────────────────

@mcp.tool()
async def list_alerts(
    alert_id: Optional[str] = None,
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Listar todos os alertas ou obter um específico.
    
    Args:
        alert_id: ID do alerta específico (opcional)
        page: Número da página
        page_size: Itens por página
    
    Returns:
        Lista de alertas com paginação
    """
    if alert_id:
        endpoint = f"/alert/by-id"
        params = {"id": alert_id}
    else:
        endpoint = "/alert"
        params = {"page": page, "pageSize": page_size}
    
    result = await api.request("GET", endpoint, params=params)
    return {
        "success": "error" not in result,
        "data": result,
        "timestamp": datetime.now().isoformat()
    }

@mcp.tool()
async def create_alert(
    name: str,
    description: str,
    alert_type: str
) -> dict:
    """
    Criar um novo alerta.
    
    Args:
        name: Nome do alerta
        description: Descrição detalhada
        alert_type: Tipo (ex: "AbruptVariation", "AverageVariation")
    
    Returns:
        Alerta criado
    """
    result = await api.request(
        "POST",
        "/alert/save",
        json_data={
            "name": name,
            "description": description,
            "type": alert_type
        }
    )
    return {
        "success": "error" not in result,
        "data": result
    }

@mcp.tool()
async def update_alert(
    alert_id: str,
    name: str = None,
    description: str = None
) -> dict:
    """
    Atualizar um alerta existente.
    
    Args:
        alert_id: ID do alerta
        name: Novo nome (opcional)
        description: Nova descrição (opcional)
    
    Returns:
        Alerta atualizado
    """
    payload = {"id": alert_id}
    if name:
        payload["name"] = name
    if description:
        payload["description"] = description
    
    result = await api.request(
        "PUT",
        "/alert/update",
        json_data=payload
    )
    return {
        "success": "error" not in result,
        "data": result
    }

@mcp.tool()
async def delete_alert(alert_id: str) -> dict:
    """
    Deletar um alerta.
    
    Args:
        alert_id: ID do alerta
    
    Returns:
        Confirmação de deleção
    """
    result = await api.request(
        "PUT",
        "/alert/delete-by-id",
        json_data={"id": alert_id}
    )
    return {
        "success": "error" not in result,
        "data": result
    }

# ─────────────────────────────────────────────────────────
# 📊 STATUS DE CONTABILIZAÇÃO
# ─────────────────────────────────────────────────────────

@mcp.tool()
async def get_accountant_status(
    serial: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> dict:
    """
    Obter status de contabilização com filtros.
    
    Args:
        serial: Serial do medidor (opcional)
        page: Página
        page_size: Itens por página
        start_date: Data inicial (YYYY-MM-DD)
        end_date: Data final (YYYY-MM-DD)
    
    Returns:
        Status de contabilização
    """
    params = {"page": page, "pageSize": page_size}
    
    if serial:
        params["serial"] = serial
    if start_date:
        params["startDateTime"] = f"{start_date}T00:00:00"
    if end_date:
        params["endDateTime"] = f"{end_date}T23:59:59"
    
    result = await api.request("GET", "/accountant-status", params=params)
    return {
        "success": "error" not in result,
        "data": result,
        "filters": params
    }

# ─────────────────────────────────────────────────────────
# ⚡ BALANÇO DE ENERGIA
# ─────────────────────────────────────────────────────────

@mcp.tool()
async def get_energy_balance(
    transformer_id: str,
    start_date: str,
    end_date: str
) -> dict:
    """
    Obter balanço de energia para um transformador.
    
    Args:
        transformer_id: ID do transformador
        start_date: Data inicial (YYYY-MM-DD)
        end_date: Data final (YYYY-MM-DD)
    
    Returns:
        Dados de balanço (consumo, geração, perdas)
    """
    result = await api.request(
        "POST",
        "/balance/get-by-date-time",
        json_data={
            "transformerId": transformer_id,
            "startDateTime": f"{start_date}T00:00:00",
            "endDateTime": f"{end_date}T23:59:59"
        }
    )
    return {
        "success": "error" not in result,
        "data": result,
        "period": {"start": start_date, "end": end_date}
    }

@mcp.tool()
async def check_reading_availability(
    transformer_id: str,
    check_date: str
) -> dict:
    """
    Verificar disponibilidade de leitura por hora.
    
    Args:
        transformer_id: ID do transformador
        check_date: Data para verificação (YYYY-MM-DD)
    
    Returns:
        Percentual de disponibilidade por hora
    """
    result = await api.request(
        "POST",
        "/balance/check-date-effectiveness",
        json_data={
            "transformerId": transformer_id,
            "checkDate": check_date
        }
    )
    return {
        "success": "error" not in result,
        "data": result,
        "date": check_date
    }

# ─────────────────────────────────────────────────────────
# 📈 VARIAÇÕES MÉDIAS
# ─────────────────────────────────────────────────────────

@mcp.tool()
async def get_daily_variation(
    serial: str,
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Obter variação média diária de um medidor.
    
    Args:
        serial: Serial do medidor
        page: Página
        page_size: Itens por página
    
    Returns:
        Dados de variação diária
    """
    result = await api.request(
        "GET",
        "/average-variation/daily",
        params={
            "serial": serial,
            "page": page,
            "pageSize": page_size
        }
    )
    return {
        "success": "error" not in result,
        "data": result
    }

@mcp.tool()
async def get_weekly_variation(
    serial: str,
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Obter variação média semanal de um medidor.
    
    Args:
        serial: Serial do medidor
        page: Página
        page_size: Itens por página
    
    Returns:
        Dados de variação semanal
    """
    result = await api.request(
        "GET",
        "/average-variation/weekly",
        params={
            "serial": serial,
            "page": page,
            "pageSize": page_size
        }
    )
    return {
        "success": "error" not in result,
        "data": result
    }

@mcp.tool()
async def get_monthly_variation(
    serial: str,
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Obter variação média mensal de um medidor.
    
    Args:
        serial: Serial do medidor
        page: Página
        page_size: Itens por página
    
    Returns:
        Dados de variação mensal
    """
    result = await api.request(
        "GET",
        "/average-variation/monthly",
        params={
            "serial": serial,
            "page": page,
            "pageSize": page_size
        }
    )
    return {
        "success": "error" not in result,
        "data": result
    }

# ─────────────────────────────────────────────────────────
# 🔴 DETECÇÃO DE VARIAÇÕES ABRUPTAS
# ─────────────────────────────────────────────────────────

@mcp.tool()
async def get_abrupt_variation_config() -> dict:
    """
    Obter configuração atual de detecção de variação abrupta.
    
    Returns:
        Percentual e intervalo de variação
    """
    result = await api.request(
        "GET",
        "/abruptvariation/get-abrupt-variation-config"
    )
    return {
        "success": "error" not in result,
        "data": result
    }

@mcp.tool()
async def update_abrupt_variation_config(
    percentage: int,
    interval_hours: int
) -> dict:
    """
    Atualizar configuração de detecção de variação abrupta.
    
    Args:
        percentage: Percentual de variação (1-100)
        interval_hours: Intervalo em horas (1-24)
    
    Returns:
        Confirmação da atualização
    """
    result = await api.request(
        "PUT",
        "/abruptvariation/update-abrupt-variation-config",
        params={
            "percentageValue": percentage,
            "interval": interval_hours
        }
    )
    return {
        "success": "error" not in result,
        "data": result,
        "config": {"percentage": percentage, "interval_hours": interval_hours}
    }

@mcp.tool()
async def execute_abrupt_variation_detection() -> dict:
    """
    Executar job de detecção de variação abrupta.
    
    Returns:
        Alarmes detectados
    """
    result = await api.request(
        "GET",
        "/abruptvariation/execute-abrupt-variation-job"
    )
    return {
        "success": "error" not in result,
        "data": result,
        "timestamp": datetime.now().isoformat()
    }

# ─────────────────────────────────────────────────────────
# 📅 CALENDÁRIOS ATIVOS
# ─────────────────────────────────────────────────────────

@mcp.tool()
async def list_active_calendars(serial: Optional[str] = None) -> dict:
    """
    Listar calendários ativos.
    
    Args:
        serial: Serial específico (opcional)
    
    Returns:
        Lista de calendários
    """
    if serial:
        endpoint = "/activecalendar/by-serial"
        params = {"serial": serial}
    else:
        endpoint = "/activecalendar"
        params = None
    
    result = await api.request("GET", endpoint, params=params)
    return {
        "success": "error" not in result,
        "data": result
    }

# ─────────────────────────────────────────────────────────
# 🗺️ LOCALIZAÇÃO / GEOGRAFIAS
# ─────────────────────────────────────────────────────────

@mcp.tool()
async def list_superintendences() -> dict:
    """
    Listar todas as superintendências.
    
    Returns:
        Lista de superintendências
    """
    result = await api.request(
        "GET",
        "/address-meters/superintendences"
    )
    return {
        "success": "error" not in result,
        "data": result
    }

@mcp.tool()
async def list_cities(superintendence: Optional[str] = None) -> dict:
    """
    Listar cidades.
    
    Args:
        superintendence: Filtrar por superintendência (opcional)
    
    Returns:
        Lista de cidades
    """
    params = {}
    if superintendence:
        params["superintendence"] = superintendence
    
    result = await api.request(
        "GET",
        "/address-meters/cities",
        params=params if params else None
    )
    return {
        "success": "error" not in result,
        "data": result
    }

@mcp.tool()
async def list_regionals(superintendence: Optional[str] = None) -> dict:
    """
    Listar regionais.
    
    Args:
        superintendence: Filtrar por superintendência (opcional)
    
    Returns:
        Lista de regionais
    """
    params = {}
    if superintendence:
        params["superintendence"] = superintendence
    
    result = await api.request(
        "GET",
        "/address-meters/regionals",
        params=params if params else None
    )
    return {
        "success": "error" not in result,
        "data": result
    }

# ============================================================
# 🏃 EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    import asyncio
    
    print("""
    ╔════════════════════════════════════════════╗
    ║   🚀 Servidor MCP FastMCP - IoG API        ║
    ║   Versão: 1.0.0                           ║
    ╚════════════════════════════════════════════╝
    
    📚 Ferramentas disponíveis:
    
    🚨 Alertas:
       - list_alerts(alert_id, page, page_size)
       - create_alert(name, description, alert_type)
       - update_alert(alert_id, name, description)
       - delete_alert(alert_id)
    
    📊 Contabilização:
       - get_accountant_status(serial, page, page_size, start_date, end_date)
    
    ⚡ Energia:
       - get_energy_balance(transformer_id, start_date, end_date)
       - check_reading_availability(transformer_id, check_date)
    
    📈 Variações:
       - get_daily_variation(serial, page, page_size)
       - get_weekly_variation(serial, page, page_size)
       - get_monthly_variation(serial, page, page_size)
    
    🔴 Variação Abrupta:
       - get_abrupt_variation_config()
       - update_abrupt_variation_config(percentage, interval_hours)
       - execute_abrupt_variation_detection()
    
    📅 Calendários:
       - list_active_calendars(serial)
    
    🗺️ Geografias:
       - list_superintendences()
       - list_cities(superintendence)
       - list_regionals(superintendence)
    
    ═════════════════════════════════════════════
    """)
    
    # Iniciar servidor
    import uvicorn
    uvicorn.run("__main__:mcp.app", host="0.0.0.0", port=3001, reload=True)
