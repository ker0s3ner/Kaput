"""Utility functions and helpers"""

import re
import logging
import os
from datetime import datetime
import ipaddress
from urllib.parse import urlparse
from colorama import Fore, Style


class Logger:
    """Simple logging utility"""
    
    def __init__(self, name):
        self.name = name
        self.logger = logging.getLogger(name)
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup logging configuration"""
        os.makedirs("logs", exist_ok=True)
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False
        if self.logger.handlers:
            return
        handler = logging.FileHandler(f"logs/{self.name}.log")
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def info(self, msg):
        """Log info message"""
        self.logger.info(msg)
    
    def error(self, msg):
        """Log error message"""
        self.logger.error(msg)
    
    def warning(self, msg):
        """Log warning message"""
        self.logger.warning(msg)


class NetworkUtils:
    """Network-related utilities"""
    
    @staticmethod
    def is_valid_ip(ip):
        """Validate IP address"""
        try:
            ipaddress.ip_address(ip)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def is_valid_domain(domain):
        """Validate domain name"""
        pattern = r'^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$'
        return re.match(pattern, domain, re.IGNORECASE) is not None

    @staticmethod
    def is_valid_target(value):
        """Return True for an IP address or a DNS name accepted by the tools."""
        value = (value or '').strip()
        return NetworkUtils.is_valid_ip(value) or NetworkUtils.is_valid_domain(value)

    @staticmethod
    def validate_url(url, schemes=('http', 'https')):
        """Validate a URL before a tool makes an outbound request."""
        parsed = urlparse((url or '').strip())
        if parsed.scheme.lower() not in schemes or not parsed.netloc:
            raise ValueError(f"URL must include a host and use one of: {', '.join(schemes)}")
        return parsed.geturl()
    
    @staticmethod
    def parse_port_range(port_spec):
        """Parse port specification (e.g., '1-1000', '80,443,8080')"""
        ports = []
        
        for part in port_spec.split(','):
            part = part.strip()
            if not part:
                continue
            if '-' in part:
                pieces = part.split('-')
                if len(pieces) != 2:
                    raise ValueError(f"Invalid port range: {part}")
                try:
                    start, end = (int(value) for value in pieces)
                except ValueError as exc:
                    raise ValueError(f"Invalid port range: {part}") from exc
                if start > end:
                    raise ValueError(f"Port range starts above its end: {part}")
                ports.extend(range(start, end + 1))
            else:
                try:
                    ports.append(int(part))
                except ValueError as exc:
                    raise ValueError(f"Invalid port: {part}") from exc
        
        if not ports or any(port < 1 or port > 65535 for port in ports):
            raise ValueError("Ports must be between 1 and 65535")
        return sorted(set(ports))
    
    @staticmethod
    def get_common_ports():
        """Return dictionary of common ports and services"""
        return {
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
            8080: 'HTTP-Proxy',
            8443: 'HTTPS-Alt',
            27017: 'MongoDB',
            6379: 'Redis'
        }


class ColorPrinter:
    """Utility for colored terminal output"""
    
    @staticmethod
    def success(msg):
        """Print success message"""
        print(f"{Fore.GREEN}[+] {msg}{Style.RESET_ALL}")
    
    @staticmethod
    def error(msg):
        """Print error message"""
        print(f"{Fore.RED}[-] {msg}{Style.RESET_ALL}")
    
    @staticmethod
    def warning(msg):
        """Print warning message"""
        print(f"{Fore.YELLOW}[!] {msg}{Style.RESET_ALL}")
    
    @staticmethod
    def info(msg):
        """Print info message"""
        print(f"{Fore.CYAN}[*] {msg}{Style.RESET_ALL}")
