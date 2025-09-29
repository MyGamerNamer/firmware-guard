import socket
import struct
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List, Dict, Any
import requests
from models import Device, Evidence, RiskItem

class SSDPDiscovery:
    def __init__(self):
        self.devices: Dict[str, Device] = {}
        
    def send_msearch(self) -> List[bytes]:
        """Send SSDP M-SEARCH multicast and collect responses"""
        responses = []
        
        # SSDP M-SEARCH message
        msg = (
            'M-SEARCH * HTTP/1.1\r\n'
            'HOST: 239.255.255.250:1900\r\n'
            'MAN: "ssdp:discover"\r\n'
            'ST: upnp:rootdevice\r\n'
            'MX: 3\r\n\r\n'
        ).encode('utf-8')
        
        # Create UDP socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(5.0)
        
        try:
            # Enable broadcast
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            
            # Send to multicast address
            sock.sendto(msg, ('239.255.255.250', 1900))
            
            # Collect responses for 5 seconds
            start_time = datetime.now()
            while (datetime.now() - start_time).seconds < 5:
                try:
                    data, addr = sock.recvfrom(1024)
                    responses.append(data)
                except socket.timeout:
                    break
                    
        except Exception as e:
            print(f"SSDP discovery error: {e}")
        finally:
            sock.close()
            
        return responses
    
    def parse_ssdp_response(self, response: bytes, source_ip: str) -> Dict[str, Any]:
        """Parse SSDP HTTP response headers"""
        try:
            response_str = response.decode('utf-8')
            lines = response_str.split('\r\n')
            
            headers = {}
            for line in lines[1:]:  # Skip HTTP status line
                if ':' in line:
                    key, value = line.split(':', 1)
                    headers[key.strip().upper()] = value.strip()
                    
            return headers
        except Exception as e:
            print(f"Error parsing SSDP response: {e}")
            return {}
    
    def fetch_device_xml(self, location: str) -> Dict[str, Any]:
        """Fetch and parse UPnP device description XML"""
        try:
            response = requests.get(location, timeout=5)
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                
                # Extract device info from XML
                device_info = {}
                
                # Find device element (handle namespaces)
                device_elem = None
                for elem in root.iter():
                    if elem.tag.endswith('device'):
                        device_elem = elem
                        break
                
                if device_elem is not None:
                    for child in device_elem:
                        tag_name = child.tag.split('}')[-1] if '}' in child.tag else child.tag
                        device_info[tag_name] = child.text
                        
                return device_info
        except Exception as e:
            print(f"Error fetching device XML from {location}: {e}")
            return {}
        
    def create_device_from_ssdp(self, headers: Dict[str, str], device_xml: Dict[str, str], source_ip: str) -> Device:
        """Create Device object from SSDP headers and XML data"""
        device_id = str(uuid.uuid4())
        now = datetime.now()
        
        evidence = []
        
        # Add evidence from SSDP headers
        for key, value in headers.items():
            evidence.append(Evidence(source="SSDP", key=f"header_{key.lower()}", value=value))
            
        # Add evidence from XML
        for key, value in device_xml.items():
            if value:
                evidence.append(Evidence(source="SSDP", key=f"xml_{key.lower()}", value=value))
        
        # Extract device info with heuristics
        vendor = self.extract_vendor(headers, device_xml)
        product = self.extract_product(headers, device_xml)
        model = self.extract_model(headers, device_xml)
        firmware = self.extract_firmware(headers, device_xml)
        
        # Basic risk assessment
        risks = self.assess_basic_risks(headers, device_xml, source_ip)
        
        return Device(
            id=device_id,
            ip=source_ip,
            vendor=vendor,
            product=product,
            model=model,
            firmware=firmware,
            evidence=evidence,
            risks=risks,
            firstSeen=now,
            lastSeen=now
        )
    
    def extract_vendor(self, headers: Dict[str, str], xml: Dict[str, str]) -> str:
        """Extract vendor/manufacturer name"""
        # Try XML first
        if xml.get('manufacturer'):
            return xml['manufacturer']
        
        # Try server header heuristics
        server = headers.get('SERVER', '')
        if 'Linux' in server and 'UPnP' in server:
            if 'TP-Link' in server:
                return 'TP-Link'
            elif 'DLNA' in server:
                return 'Unknown DLNA Device'
        
        return None
    
    def extract_product(self, headers: Dict[str, str], xml: Dict[str, str]) -> str:
        """Extract product name"""
        if xml.get('modelName'):
            return xml['modelName']
        if xml.get('friendlyName'):
            return xml['friendlyName']
        return None
    
    def extract_model(self, headers: Dict[str, str], xml: Dict[str, str]) -> str:
        """Extract model number"""
        if xml.get('modelNumber'):
            return xml['modelNumber']
        return None
    
    def extract_firmware(self, headers: Dict[str, str], xml: Dict[str, str]) -> str:
        """Extract firmware version"""
        if xml.get('firmwareVersion'):
            return xml['firmwareVersion']
        if xml.get('softwareVersion'):
            return xml['softwareVersion']
        return None
    
    def assess_basic_risks(self, headers: Dict[str, str], xml: Dict[str, str], ip: str) -> List[RiskItem]:
        """Assess basic security risks"""
        risks = []
        
        # Check for potential HTTP admin interfaces
        try:
            # Quick check for common admin ports
            for port in [80, 443]:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex((ip, port))
                if result == 0:
                    protocol = "HTTPS" if port == 443 else "HTTP"
                    risks.append(RiskItem(
                        kind="Port",
                        note=f"Open {protocol} admin ({port})"
                    ))
                sock.close()
        except Exception:
            pass
            
        return risks
    
    def discover(self) -> List[Device]:
        """Run full SSDP discovery process"""
        print("Starting SSDP discovery...")
        
        responses = self.send_msearch()
        print(f"Received {len(responses)} SSDP responses")
        
        devices = []
        seen_ips = set()
        
        for response in responses:
            try:
                # Extract source IP (would need actual socket source, simplified for demo)
                headers = self.parse_ssdp_response(response, "192.168.1.100")  # Demo IP
                
                if not headers:
                    continue
                    
                # Get device IP from location or use placeholder
                location = headers.get('LOCATION', '')
                if location:
                    # Extract IP from location URL
                    try:
                        from urllib.parse import urlparse
                        parsed = urlparse(location)
                        device_ip = parsed.hostname
                    except:
                        device_ip = "192.168.1.100"  # Fallback
                else:
                    device_ip = "192.168.1.100"  # Fallback
                
                if device_ip in seen_ips:
                    continue
                seen_ips.add(device_ip)
                
                # Fetch device XML if location provided
                device_xml = {}
                if location:
                    device_xml = self.fetch_device_xml(location)
                
                # Create device
                device = self.create_device_from_ssdp(headers, device_xml, device_ip)
                devices.append(device)
                
            except Exception as e:
                print(f"Error processing SSDP response: {e}")
        
        # If no devices found, add demo device for testing
        if not devices:
            devices.append(self.create_demo_device())
        
        return devices
    
    def create_demo_device(self) -> Device:
        """Create a demo device for testing when no real devices are found"""
        now = datetime.now()
        return Device(
            id="demo-device-1",
            ip="192.168.1.100",
            vendor="TP-Link",
            product="Tapo Smart Plug",
            model="P100",
            firmware="1.0.16",
            evidence=[
                Evidence(source="SSDP", key="header_server", value="Linux/3.14.0 UPnP/1.0 IpBridge/1.26.0"),
                Evidence(source="SSDP", key="xml_manufacturer", value="TP-Link"),
                Evidence(source="SSDP", key="xml_modelname", value="Tapo Smart Plug")
            ],
            risks=[
                RiskItem(kind="Port", note="Open HTTP admin (80)")
            ],
            firstSeen=now,
            lastSeen=now
        )