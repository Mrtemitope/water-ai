import os
import json
import logging
from fastapi import APIRouter, Request, HTTPException, Header, Depends
from app.agents.action_router import action_router
from app.security.audit_log import audit_logger

logger =logging.getLogger("WaterAI_MCP_Gateway")
router = APIRouter(prefix="/mcp", tags=["MCP Gateway"])

MCP_API_KEY = os.getenv("MCP_API_KEY")

def verify_mcp_api_key(Authorization: str=Header(...)) -> None:
    """Security Middleware: Ensures only the orchestrator can call this gateway."""
    if not Authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header format")

    token = Authorization.split(" ")[1]
    if token != MCP_API_KEY:
        logger.warning(f"Unauthorized MCP access attempt with token: {token[:5]}...")
        raise HTTPException(status_code=401, detail="Invalid MCP API Key")
    return None

@router.post("/")
async def mcp_gateway(request: Request, _: bool = Depends(verify_mcp_api_key)):
    """
    The single entry point for all MCP JSON-RPC 2.0 requests.
    """
    try:
        payload = await request.json()
    except json.JSONDecodeError:
        return {"jsonrpc": "2.0", "error": {"code": -32700, "message": "Parse error"}, "id": None}


    method = payload.get("method")
    params = payload.get("params", {})
    request_id = payload.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id":request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "Watter AI Gateway", "version": "1.0.0"}
            }
        }


    if method == "tools/list":
        tools = []
        for name, tool in action_router.get_available_tools().items():
            tools.append({
                "name": name,
                "description": tool if isinstance(tool, str) else tool.get("description", ""),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "args": {"type": "object", "description": "Arguments for the tool"}
                    },
                    "required": ["args"]
                }
            }) 
        return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": tools}}


    if method == "tools/call":
        tool_name = params.get("name")
        tool_args = params.get("arguments", {})

        if "args" in tool_args:
            tool_args = tool_args["args"]

        logger.info(f"MCP Gateway: Executing tool '{tool_name}' with args: {tool_args}")

        result = await action_router.route_action(tool_name, tool_args)

        status = str(result.get("status") or "unknown")
        audit_logger.log_event("MCP_USER", "MCP_TOOL_CALL", f"{tool_name}", status)

        if result.get("status") == "success":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{"type" : "text", "text": json.dumps(result.get("data", {}))}]
                }
            }
        else:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32603, "message":result.get("message", "Tool execution failed")}
            }
        

    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }