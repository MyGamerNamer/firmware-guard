from pydantic import BaseModel
from typing import List, Optional, Literal
from datetime import datetime

class Evidence(BaseModel):
    source: Literal['SSDP', 'mDNS', 'HTTP', 'SNMP', 'Heuristic']
    key: str
    value: str

class RiskItem(BaseModel):
    kind: Literal['CVE', 'KEV', 'Port', 'DefaultCredsHint']
    id: Optional[str] = None
    severity: Optional[int] = None
    note: Optional[str] = None

class Device(BaseModel):
    id: str
    ip: str
    mac: Optional[str] = None
    vendor: Optional[str] = None
    product: Optional[str] = None
    model: Optional[str] = None
    firmware: Optional[str] = None
    evidence: List[Evidence] = []
    risks: List[RiskItem] = []
    update: Optional[dict] = None  # {latest?: string, url?: string}
    firstSeen: datetime
    lastSeen: datetime

class DiscoveryResponse(BaseModel):
    jobId: str
    startedAt: datetime

class DevicesResponse(BaseModel):
    devices: List[Device]