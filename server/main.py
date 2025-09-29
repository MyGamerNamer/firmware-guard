from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uuid
from datetime import datetime
from typing import List

from models import Device, DiscoveryResponse, DevicesResponse
from discovery import SSDPDiscovery

app = FastAPI(title="FWGuard Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
devices_store: List[Device] = []
discovery_service = SSDPDiscovery()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/discover/run", response_model=DiscoveryResponse)
async def run_discovery():
    """Trigger SSDP discovery and update device store"""
    global devices_store
    
    job_id = str(uuid.uuid4())
    started_at = datetime.now()
    
    # Run discovery
    discovered_devices = discovery_service.discover()
    
    # Update devices store (replace for MVP)
    devices_store = discovered_devices
    
    return DiscoveryResponse(jobId=job_id, startedAt=started_at)

@app.get("/devices", response_model=DevicesResponse)
async def get_devices():
    """Get all discovered devices"""
    return DevicesResponse(devices=devices_store)

@app.get("/devices/{device_id}", response_model=Device)
async def get_device(device_id: str):
    """Get a specific device by ID"""
    for device in devices_store:
        if device.id == device_id:
            return device
    
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Device not found")

@app.post("/reports/export")
async def export_report():
    """Export current device data as JSON"""
    from fastapi.responses import JSONResponse
    
    export_data = {
        "timestamp": datetime.now().isoformat(),
        "total_devices": len(devices_store),
        "devices": [device.model_dump(mode='json') for device in devices_store],
        "summary": {
            "vendors": list(set(d.vendor for d in devices_store if d.vendor)),
            "total_risks": sum(len(d.risks) for d in devices_store),
            "devices_with_risks": len([d for d in devices_store if len(d.risks) > 0])
        }
    }
    
    return JSONResponse(
        content=export_data,
        headers={"Content-Disposition": "attachment; filename=fwguard-report.json"}
    )

if __name__ == "__main__":
    import uvicorn
    import asyncio
    
    # Use asyncio.run to avoid debugger compatibility issues with Python 3.13
    async def main():
        config = uvicorn.Config(app, host="127.0.0.1", port=8000)
        server = uvicorn.Server(config)
        await server.serve()
    
    asyncio.run(main())