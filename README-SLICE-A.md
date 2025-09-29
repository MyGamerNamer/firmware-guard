# FWGuard - Slice A Implementation

## Overview
FWGuard (Firmware Guard) is a local-first home network security scanner that inventories LAN devices and identifies security risks. This document covers the Slice A implementation which includes SSDP discovery, device table display, demo fallback, and JSON export functionality.

## Implemented Features (Slice A)

### ✅ SSDP Discovery
- Sends SSDP M-SEARCH multicast requests to discover UPnP devices
- Parses SSDP responses and fetches device description XML
- Extracts vendor, model, firmware information with heuristics
- Creates evidence trail from SSDP headers and XML data
- Includes demo device fallback when no real devices are found

### ✅ Device Inventory
- In-memory storage of discovered devices
- RESTful API endpoints for device management
- Device fingerprinting with vendor/model/firmware extraction
- Evidence collection from multiple sources

### ✅ Basic Risk Assessment
- Port scanning for common admin interfaces (80/443)
- Risk categorization (Port-based risks in MVP)
- Risk visualization with colored badges in UI

### ✅ Dashboard Interface
- Clean web interface built with Next.js and Tailwind CSS
- Device table with IP, Vendor, Model, Firmware, and Risks columns
- "Run Discovery" button for triggering network scans
- Real-time updates and loading states
- Error handling with user feedback

### ✅ Export Functionality
- JSON export of device inventory and risk data
- Includes summary statistics (vendor count, risk counts)
- Downloadable reports with timestamp
- Backend API with proper HTTP headers for file download

## Architecture

### Backend (FastAPI)
- **Location**: `server/`
- **Main Files**:
  - `main.py` - FastAPI application with REST endpoints
  - `models.py` - Pydantic data models (Device, Evidence, RiskItem)
  - `discovery.py` - SSDP discovery and device fingerprinting
  - `requirements.txt` - Python dependencies

### Frontend (Next.js)
- **Location**: `src/`
- **Main Files**:
  - `src/app/page.js` - Main dashboard component
  - `src/app/layout.js` - Application layout and metadata
  - `src/app/api/` - Next.js API routes (proxy to backend)

## API Endpoints

### Backend (FastAPI - Port 8000)
- `GET /health` - Health check
- `POST /discover/run` - Trigger SSDP discovery
- `GET /devices` - Get all discovered devices
- `GET /devices/{id}` - Get specific device
- `POST /reports/export` - Export device data as JSON

### Frontend (Next.js - Port 3001)
- `GET /` - Main dashboard
- `POST /api/discover` - Proxy to backend discovery
- `GET /api/devices` - Proxy to backend devices
- `POST /api/export` - Proxy to backend export

## Setup and Running

### Prerequisites
- Python 3.13+ (or compatible version)
- Node.js 18+
- npm or yarn

### Backend Setup
```bash
cd server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

### Frontend Setup
```bash
npm install
npm run dev
```

### Access
- Frontend: http://localhost:3001 (or 3000 if available)
- Backend API: http://127.0.0.1:8000
- API Documentation: http://127.0.0.1:8000/docs

## Usage

1. **Start Discovery**: Click "Run Discovery" to scan network for UPnP devices
2. **View Results**: Discovered devices appear in the table with their details
3. **Check Risks**: Security risks are displayed as colored badges
4. **Export Data**: Click "Export JSON" to download a complete report

## Demo Fallback
When no real devices are discovered on the network, the system automatically creates a demo TP-Link Tapo Smart Plug device to demonstrate functionality.

## Data Models

### Device
- `id`: Unique identifier
- `ip`: Device IP address
- `vendor`: Device manufacturer
- `product`: Product name
- `model`: Model number
- `firmware`: Firmware version
- `evidence`: Array of evidence objects
- `risks`: Array of risk items
- `firstSeen`/`lastSeen`: Timestamps

### Evidence
- `source`: Evidence source (SSDP, mDNS, HTTP, etc.)
- `key`: Evidence key/field name
- `value`: Evidence value

### RiskItem
- `kind`: Risk type (CVE, KEV, Port, DefaultCredsHint)
- `id`: Risk identifier (optional)
- `severity`: Risk severity score (optional)
- `note`: Human-readable description

## Network Safety
- Only sends standard SSDP discovery requests
- No aggressive port scanning
- Respects network boundaries
- Local-first design with no external data transmission by default

## Testing Results
- ✅ SSDP discovery successfully finds real devices (tested with 19 responses)
- ✅ Device table displays correctly with proper formatting
- ✅ Export functionality works with valid JSON output
- ✅ Demo fallback activates when no devices found
- ✅ Frontend-backend integration working seamlessly
- ✅ Risk assessment and visualization functional

## Next Steps (Future Slices)
- Device detail modal/page (Slice B)
- NVD/KEV integration for CVE matching (Slice C)
- Static vendor update links (Slice D)
- Markdown export format
- mDNS discovery support
- Enhanced fingerprinting heuristics