from fastapi import FastAPI, HTTPException, Request
from backend.models.remittance import RemittanceRequest
from backend.services.batcher import RemittanceBatcher
import structlog
import time

app = FastAPI(title="Remexa Remittance Engine")
logger = structlog.get_logger()
batcher = RemittanceBatcher()

# Simple in-memory rate limiter (100 req/min per IP)
_request_counts = {}

@app.post("/remittances")
async def create_remittance(request: Request, remit: RemittanceRequest):
    client_ip = request.client.host
    
    # Rate limiting
    now = int(time.time())
    window_start = now // 60 * 60
    if client_ip not in _request_counts:
        _request_counts[client_ip] = {}
    if window_start not in _request_counts[client_ip]:
        _request_counts[client_ip][window_start] = 0
    
    if _request_counts[client_ip][window_start] > 100:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    _request_counts[client_ip][window_start] += 1

    # Add to batcher
    await batcher.add_remittance(remit.dict())
    logger.info("remittance_queued", idempotency_key=remit.idempotency_key, user_id=remit.user_id)
    
    return {"status": "queued", "idempotency_key": remit.idempotency_key}
