"""Vulnerability scanning and CVE detection tools"""

import requests
import json
import time
import socket
import os
import subprocess
from datetime import datetime
from .utils import ColorPrinter


class CVEScanner:
    """CVE (Common Vulnerabilities and Exposures) scanner"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'PenTest-Terminal/2.0'
        })
    
    def scan_target(self, target, service_info=None):
        """Scan target for known vulnerabilities
        
        Args:
            target: Target IP/hostname
            service_info: Dictionary of discovered services {port: service_name}
            
        Returns:
            List of found vulnerabilities
        """
        vulnerabilities = []
        ColorPrinter.info(f"Scanning {target} for CVEs")
        
        # If service info provided, scan specific services
        if service_info:
            for port, service in service_info.items():
                vulns = self._scan_service(service, port, str(service))
                vulnerabilities.extend(vulns)
        else:
            # Generic scan - try common services
            common_services = {
                21: 'FTP',
                22: 'SSH',
                23: 'Telnet',
                25: 'SMTP',
                53: 'DNS',
                80: 'HTTP',
                110: 'POP3',
                143: 'IMAP',
                443: 'HTTPS',
                445: 'SMB',
                3306: 'MySQL',
                3389: 'RDP',
                5432: 'PostgreSQL',
                5900: 'VNC',
                8080: 'HTTP-Proxy'
            }
            
            for port, service in common_services.items():
                try:
                    # Check if port is open
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(2)
                    result = sock.connect_ex((target, port))
                    sock.close()
                    
                    if result == 0:
                        vulns = self._scan_service(service, port, "")
                        vulnerabilities.extend(vulns)
                except:
                    pass
        
        return vulnerabilities
    
    def _scan_service(self, service, port, evidence=""):
        """Scan specific service for vulnerabilities
        
        Args:
            service: Service name
            port: Port number
            
        Returns:
            List of vulnerabilities for this service
        """
        vulnerabilities = []
        service = str(service).upper()
        service_key = next((key for key in ('HTTP', 'SSH', 'FTP', 'MYSQL', 'POSTGRESQL') if key in service), service)

        # A service name alone cannot prove a vulnerable version. Do not emit
        # fabricated CVE findings without a banner/version to correlate.
        version_evidence = str(evidence or "")
        if not any(char.isdigit() for char in version_evidence):
            return vulnerabilities
        
        # Known vulnerable software versions
        vulnerable_software = {
            'HTTP': [
                {'software': 'Apache 2.4.1', 'cve': 'CVE-2013-6438', 'severity': 'Medium'},
                {'software': 'Apache 2.4.49', 'cve': 'CVE-2021-41773', 'severity': 'Critical'},
                {'software': 'Nginx 1.0.6', 'cve': 'CVE-2009-3898', 'severity': 'High'},
                {'software': 'IIS 6.0', 'cve': 'CVE-2017-7269', 'severity': 'Critical'}
            ],
            'SSH': [
                {'software': 'OpenSSH 5.x', 'cve': 'CVE-2012-0814', 'severity': 'Medium'},
                {'software': 'OpenSSH 7.2', 'cve': 'CVE-2016-6515', 'severity': 'High'}
            ],
            'FTP': [
                {'software': 'vsftpd 2.3.4', 'cve': 'CVE-2011-2523', 'severity': 'Critical'}
            ],
            'MYSQL': [
                {'software': 'MySQL 5.1.x', 'cve': 'CVE-2010-0733', 'severity': 'Critical'}
            ],
            'POSTGRESQL': [
                {'software': 'PostgreSQL 9.0', 'cve': 'CVE-2010-3739', 'severity': 'High'}
            ]
        }
        
        if service_key in vulnerable_software:
            for vuln in vulnerable_software[service_key]:
                software_version = vuln['software'].split()[-1]
                if software_version.lower() in version_evidence.lower():
                    vulnerabilities.append({
                        'service': service_key,
                        'port': port,
                        'cve': vuln['cve'],
                        'severity': vuln['severity'],
                        'description': f"Matched public banner evidence: {vuln['software']} vulnerability"
                    })
        
        return vulnerabilities
    
    def search_cve(self, keyword):
        """Search CVE database for specific keyword
        
        Args:
            keyword: Search term
            
        Returns:
            List of matching CVEs
        """
        cves = []
        ColorPrinter.info(f"Searching CVE database for: {keyword}")
        
        try:
            # Using NVD (National Vulnerability Database) API
            url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch={keyword}"
            response = self.session.get(url, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                for item in data.get('vulnerabilities', [])[:10]:  # Limit to 10 results
                    cve_item = item.get('cve', {})
                    cve_id = cve_item.get('id', 'Unknown')
                    description = cve_item.get('descriptions', [{}])[0].get('value', 'No description')
                    severity = 'Unknown'
                    
                    # Extract severity if available
                    metrics = cve_item.get('metrics', {})
                    if 'cvssMetricV31' in metrics:
                        severity = metrics['cvssMetricV31'][0]['cvssData'].get('baseSeverity', 'Unknown')
                    elif 'cvssMetricV2' in metrics:
                        severity = metrics['cvssMetricV2'][0]['cvssData'].get('baseScore', 'Unknown')
                    
                    cves.append({
                        'cve': cve_id,
                        'description': description[:100] + '...' if len(description) > 100 else description,
                        'severity': severity
                    })
            else:
                ColorPrinter.warning("NVD API unavailable; no unverified fallback results returned")
                
        except Exception as e:
            ColorPrinter.warning(f"CVE search failed: {str(e)}")
        
        return cves
    
    def _get_sample_cves(self, keyword):
        """Return sample CVE data for demonstration"""
        sample_cves = [
            {
                'cve': 'CVE-2021-44228',
                'description': 'Apache Log4j2 JNDI features do not protect against...',
                'severity': 'Critical'
            },
            {
                'cve': 'CVE-2021-41773',
                'description': 'A flaw was found in a change made to path normalization...',
                'severity': 'High'
            },
            {
                'cve': 'CVE-2017-0144',
                'description': 'The SMBv1 server in Microsoft Windows Vista SP2...',
                'severity': 'Critical'
            },
            {
                'cve': 'CVE-2014-0160',
                'description': 'The TLS and SSL protocols in OpenSSL do not properly...',
                'severity': 'High'
            }
        ]
        
        # Filter by keyword
        keyword = keyword.lower()
        filtered = [cve for cve in sample_cves if keyword in cve['description'].lower() or keyword in cve['cve'].lower()]
        return filtered


class ConfigurationAuditor:
    """Security configuration auditor"""
    
    def __init__(self):
        pass
    
    def audit_system(self, target):
        """Audit system security configuration
        
        Args:
            target: Target system
            
        Returns:
            Dictionary of audit findings
        """
        findings = {
            'passed': [],
            'warnings': [],
            'failures': []
        }
        
        if str(target).lower() not in {'localhost', '127.0.0.1', '::1'}:
            findings['warnings'].append('Remote configuration audit is not implemented; no remote claims were made.')
            return findings

        ColorPrinter.info('Auditing local security configuration')
        if os.name == 'posix':
            sshd = '/etc/ssh/sshd_config'
            if os.path.exists(sshd):
                text = open(sshd, encoding='utf-8', errors='ignore').read()
                if any(line.strip().lower() == 'permitrootlogin no' for line in text.splitlines()):
                    findings['passed'].append('SSH root login disabled')
                else:
                    findings['warnings'].append('SSH root login setting was not confirmed as disabled')
            else:
                findings['warnings'].append('OpenSSH server configuration not present')
            try:
                result = subprocess.run(['sh', '-c', 'command -v pfctl || command -v ufw || command -v firewall-cmd'], capture_output=True, text=True, timeout=3)
                (findings['passed'] if result.stdout.strip() else findings['warnings']).append('A firewall management tool is available' if result.stdout.strip() else 'No supported firewall management tool detected')
            except Exception as exc:
                findings['warnings'].append(f'Firewall check failed: {exc}')
        else:
            findings['warnings'].append('Local checks are currently implemented for POSIX hosts only.')
        
        return findings


class ComplianceChecker:
    """Security compliance checker"""
    
    def __init__(self):
        pass
    
    def check_compliance(self, target, standard='PCI-DSS'):
        """Check compliance with security standards
        
        Args:
            target: Target system
            standard: Compliance standard (PCI-DSS, HIPAA, ISO27001)
            
        Returns:
            Dictionary of compliance report
        """
        ColorPrinter.info(f"Checking {standard} compliance for {target}")
        return {
            'standard': standard.upper(),
            'status': 'not_assessed',
            'scores': {},
            'overall_score': None,
            'compliant': None,
            'limitations': ['Compliance requires documented controls, evidence, and scope-specific review; this toolkit does not fabricate a score.']
        }


# Convenience functions
def scan_for_cves(target, service_info=None):
    """Convenience function for CVE scanning"""
    scanner = CVEScanner()
    return scanner.scan_target(target, service_info)

def search_cve_database(keyword):
    """Convenience function for CVE search"""
    scanner = CVEScanner()
    return scanner.search_cve(keyword)

def audit_configuration(target):
    """Convenience function for configuration audit"""
    auditor = ConfigurationAuditor()
    return auditor.audit_system(target)

def check_compliance(target, standard='PCI-DSS'):
    """Convenience function for compliance checking"""
    checker = ComplianceChecker()
    return checker.check_compliance(target, standard)
