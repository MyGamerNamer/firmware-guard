# FWGuard (Firmware Guard)

**Local-first home network security scanner for technical homeowners and SOHO users**

## Overview

FWGuard is a comprehensive, privacy-focused tool that inventories home-LAN devices, identifies vendor/model/firmware information, maps devices to known security risks (CVE/KEV, configuration issues), and provides clear update/fix guidance. Built with a local-first approach, FWGuard runs entirely on your local network without requiring cloud services.

## Objective

Provide technical homeowners and small office/home office (SOHO) users on Windows/macOS/Linux with a single-LAN security assessment tool that:

- Discovers and fingerprints network devices automatically
- Identifies security risks and vulnerabilities
- Provides actionable update guidance
- Maintains complete privacy with local-only operation
- Offers optional CVE/KEV integration for enhanced risk assessment

## Target Users

- **Technical homeowners** managing their home network security
- **SOHO users** needing network device oversight
- **Privacy-conscious users** requiring local-first solutions
- **Cross-platform users** on Windows, macOS, and Linux

## Key Features

### Core Capabilities
- **Device Discovery**: SSDP/UPnP probing, mDNS browsing, HTTP banner checking
- **Identity Extraction**: Vendor, product/model, firmware detection with evidence trails
- **Risk Assessment**: CVE/KEV mapping, configuration issue detection, port analysis
- **Update Guidance**: Vendor-specific firmware update links and recommendations
- **Privacy-First**: Local-only operation with optional external risk data

### Technical Highlights
- **Local-First Architecture**: No cloud dependency by default
- **Evidence-Based Analysis**: Complete audit trail of discovery methods
- **Configurable Risk Sources**: Optional NVD/KEV integration via feature flags
- **Cross-Platform Support**: Consistent experience across operating systems
- **Export Capabilities**: JSON and Markdown reporting

## Architecture

### Frontend
- **Technology**: Next.js (App Router, TypeScript)
- **UI Framework**: Tailwind CSS for responsive design
- **API Integration**: Next.js API routes proxy to backend (avoids CORS)
- **Port**: 3000/3001

### Backend
- **Technology**: Python FastAPI
- **Server**: http://127.0.0.1:8000
- **Storage**: In-memory with optional JSON persistence
- **Discovery**: SSDP/UPnP, mDNS, HTTP banner analysis

### Data Models

#### Device
```typescript
{
  id: string;
  ip: string;
  mac?: string;
  vendor?: string;
  product?: string;
  model?: string;
  firmware?: string;
  evidence: Evidence[];
  risks: RiskItem[];
  update?: { latest?: string; url?: string };
  firstSeen: ISO;
  lastSeen: ISO;
}
```

#### Evidence
```typescript
{
  source: 'SSDP' | 'mDNS' | 'HTTP' | 'SNMP' | 'Heuristic';
  key: string;
  value: string;
}
```

#### RiskItem
```typescript
{
  kind: 'CVE' | 'KEV' | 'Port' | 'DefaultCredsHint';
  id?: string;
  severity?: number;
  note?: string;
}
```

## API Documentation

### Backend Endpoints (FastAPI)

- `GET /health` → `{status:"ok"}`
- `POST /discover/run` → `{jobId, startedAt}` - Triggers SSDP discovery
- `GET /devices` → `{devices: Device[]}` - Returns all discovered devices
- `GET /devices/:id` → `Device` - Returns specific device details
- `POST /reports/export` → JSON/Markdown export

### Frontend Routes (Next.js)

- `/` - Main dashboard with device table and controls
- `/devices/[id]` - Device detail view (Slice B+)
- `/api/discover` - Proxy to backend discovery endpoint
- `/api/devices` - Proxy to backend devices endpoint
- `/api/export` - Proxy to backend export endpoint

## Implementation Roadmap

### ✅ Slice A (MVP Core) - **IMPLEMENTED**
**Status**: Fully functional and tested

**Features**:
- SSDP discovery with device table display
- Demo fallback for networks without UPnP devices
- JSON export functionality
- Basic device fingerprinting
- Port-based risk assessment

**Components**:
- FastAPI backend with SSDP discovery engine
- Next.js dashboard with device table
- In-memory device storage
- Export functionality with downloadable reports

### 🔄 Slice B (Enhanced Details) - **PLANNED**
**Target**: Device detail views with comprehensive evidence display

**Features**:
- Device detail modal/page with full evidence display
- Enhanced risk visualization with severity indicators
- Advanced fingerprinting heuristics
- Basic HTTP banner analysis integration

**Components**:
- Device detail UI components
- Enhanced evidence collection system
- Improved risk categorization

### 🔄 Slice C (CVE/KEV Integration) - **PLANNED**
**Target**: External vulnerability database integration

**Features**:
- NVD API integration for CVE lookup
- CISA KEV overlay for critical vulnerabilities
- CPE (Common Platform Enumeration) generation from device data
- Confidence-based CVE matching (evidence threshold ≥2)
- KEV badges and priority indicators

**Components**:
- CVE/KEV integration service
- Enhanced risk scoring system
- Vulnerability database caching

### 🔄 Slice D (Update Management) - **PLANNED**
**Target**: Comprehensive update guidance system

**Features**:
- Static vendor mapping for common devices (TP-Link, Google, Roku, etc.)
- Firmware update links and vendor support pages
- Update status tracking and recommendations
- Markdown export format support

**Components**:
- Vendor database with update URLs
- Update status tracking system
- Enhanced reporting formats

## Setup and Installation

### Prerequisites
- **Python**: 3.13+ (or compatible version)
- **Node.js**: 18+
- **Package Manager**: npm or yarn

### Quick Start

1. **Clone Repository**
```bash
git clone [repository-url]
cd firmware-guard
```

2. **Backend Setup**
```bash
cd server
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **Frontend Setup**
```bash
cd ..
npm install
```

4. **Start Services**

**Backend** (Terminal 1):
```bash
cd server
source venv/bin/activate
python3 main.py
```

**Frontend** (Terminal 2):
```bash
npm run dev
```

5. **Access Application**
- **Dashboard**: http://localhost:3001 (or 3000)
- **API Documentation**: http://127.0.0.1:8000/docs
- **Health Check**: http://127.0.0.1:8000/health

## Configuration

### Environment Variables

#### Frontend (.env.local)
```env
NEXT_PUBLIC_BACKEND_BASE_URL=http://127.0.0.1:8000
```

#### Backend (server/.env)
```env
ENABLE_NVD=true|false
ENABLE_KEV=true|false
NVD_API_KEY=your_optional_nvd_api_key
```

### Privacy Settings
- **Default**: Local-only operation, no external network calls
- **Optional**: NVD/KEV integration (requires explicit enablement)
- **No Telemetry**: All data stays on your local network

## Usage Guide

### Basic Operation

1. **Run Discovery**
   - Click "Run Discovery" to scan your network
   - Wait for SSDP responses (typically 5-10 seconds)
   - View discovered devices in the table

2. **Review Results**
   - Check device details (IP, Vendor, Model, Firmware)
   - Review security risks indicated by colored badges
   - Note evidence sources for each device

3. **Export Data**
   - Click "Export JSON" to download complete device inventory
   - Reports include device details, risks, and summary statistics

### Advanced Features

- **Demo Mode**: Automatic fallback demo device when no network devices found
- **Real-time Updates**: Live device status and risk updates
- **Evidence Tracking**: Complete audit trail of discovery methods
- **Risk Visualization**: Color-coded risk indicators and severity levels

## Development

### Project Structure
```
firmware-guard/
├── src/                    # Next.js frontend
│   ├── app/
│   │   ├── page.js        # Main dashboard
│   │   ├── layout.js      # App layout
│   │   └── api/           # API proxy routes
│   └── ...
├── server/                 # FastAPI backend
│   ├── main.py            # FastAPI application
│   ├── models.py          # Data models
│   ├── discovery.py       # SSDP discovery engine
│   └── requirements.txt   # Python dependencies
├── public/                 # Static assets
└── package.json           # Node.js dependencies
```

### Development Workflow

1. **Start Development Servers**
```bash
# Terminal 1 - Backend
cd server && source venv/bin/activate && python3 main.py

# Terminal 2 - Frontend
npm run dev
```

2. **API Testing**
```bash
# Test discovery
curl -X POST http://127.0.0.1:8000/discover/run

# Get devices
curl http://127.0.0.1:8000/devices

# Export report
curl -X POST http://127.0.0.1:8000/reports/export
```

3. **Build for Production**
```bash
npm run build
npm run start
```

## Security Considerations

### Network Safety
- **Non-aggressive scanning**: Only standard SSDP discovery requests
- **Respectful timing**: Appropriate delays between requests
- **No exploitation**: Read-only analysis, no device modification
- **Local boundary respect**: Operates within LAN scope only

### Privacy Protection
- **Local-first design**: No data leaves your network by default
- **Optional external calls**: CVE/KEV integration requires explicit opt-in
- **No credential storage**: Does not store or transmit authentication data
- **Audit trail**: Complete evidence logging for transparency

### Permissions
- **No admin privileges required**: Runs with standard user permissions
- **Network access only**: Standard UDP multicast for SSDP discovery
- **Read-only operations**: No device configuration changes

## Testing and Validation

### Acceptance Criteria

#### ✅ Discovery
- Successfully populates devices on typical home LANs
- Shows demo device when no real devices respond
- Completes discovery within reasonable timeframe (5-10 seconds)

#### ✅ Identity
- Each device shows at least IP address
- Vendor/model/firmware populated when available
- Evidence entries document data sources

#### ✅ Risks
- Port/banner hints create appropriate RiskItem entries
- CVE/KEV integration (when enabled) shows plausible matches only
- KEV items are visibly flagged with appropriate badges

#### ✅ Export
- Produces valid JSON files with complete device data
- Includes summary statistics and metadata
- Files download successfully with proper formatting

#### ✅ Local-first Operation
- Functions correctly with internet disconnected
- Only external calls are optional NVD/KEV (when enabled)
- No telemetry or tracking

## Troubleshooting

### Common Issues

**Backend Connection Error**
```
Solution: Ensure FastAPI server is running on port 8000
Check: curl http://127.0.0.1:8000/health
```

**No Devices Found**
```
Solution: Normal on networks without UPnP devices
Result: Demo device will automatically appear
```

**Python/Node.js Version Issues**
```
Requirements: Python 3.13+, Node.js 18+
Check: python3 --version && node --version
```

## Contributing

### Development Setup
1. Fork the repository
2. Follow setup instructions above
3. Create feature branch for changes
4. Test thoroughly before submitting PR

### Code Style
- **Frontend**: ESLint + Prettier for JavaScript/TypeScript
- **Backend**: Black formatter for Python code
- **Documentation**: Markdown with consistent formatting

## License

[License information to be added]

## Support

- **Issues**: Report bugs via GitHub issues
- **Documentation**: This README and inline code comments
- **API Docs**: Available at http://127.0.0.1:8000/docs when backend running

---

**FWGuard** - Keeping your home network secure, locally and privately.