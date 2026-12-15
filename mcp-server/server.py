import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app import app,items,stock_change,auth
from mcp.server.fastmcp import FastMCP,Context
from mcp.server.transport_security import TransportSecuritySettings
from starlette.middleware.wsgi import WSGIMiddleware
from starlette.responses import JSONResponse
import uvicorn
m=FastMCP('Stockroom',stateless_http=True,json_response=True,transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False))
@m.tool()
def inventory(sku:str='')->list[dict]:
    """Read inventory, optionally by SKU."""
    return [r for r in items() if not sku or r['sku']==sku.upper()]
@m.tool()
def set_stock(sku:str,stock:int,ctx:Context)->dict:
    """Replace on-hand quantity. Writer only."""
    if auth(ctx.request_context.request.headers.get('authorization',''))!='WRITER':raise ValueError('Writer required')
    return stock_change(sku,stock)
server=m.streamable_http_app()
web=WSGIMiddleware(app)
from starlette.middleware.base import BaseHTTPMiddleware
async def protect(request,call_next):
    if request.url.path=='/mcp':
        if not auth(request.headers.get('authorization','')):return JSONResponse({'error':'Agent token required'},401)
    return await call_next(request)
server.add_middleware(BaseHTTPMiddleware,dispatch=protect)
server.mount('/',web)
if __name__=='__main__':uvicorn.run(server,host=os.getenv('HOST','127.0.0.1'),port=int(os.getenv('PORT','3000')))
