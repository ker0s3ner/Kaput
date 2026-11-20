"""Network reconnaissance modules"""

import socket
import subprocess
import re
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from .utils import NetworkUtils, ColorPrinter


class NetworkRecon:
    """Network reconnaissance tools"""
    
    @staticmethod
    def discover_hosts(network):
        """Discover active hosts in a network using ping
        
        Args:
            network: Network in CIDR notation (e.g., 192.168.1.0/24)
        
        Returns:
            List of active IP addresses
        """
        active_hosts = []
        
        try:
            # Parse network
            import ipaddress
            network_obj = ipaddress.ip_network(network, strict=False)
            
            # Parallel discovery keeps small authorized ranges practical while
            # avoiding the sequential timeout that made the old implementation
            # appear hung on /24 networks.
            addresses = [str(ip) for ip in network_obj.hosts()]
            with ThreadPoolExecutor(max_workers=min(64, max(1, len(addresses)))) as pool:
                futures = {pool.submit(NetworkRecon._ping_host, ip): ip for ip in addresses}
                for future in as_completed(futures):
                    if future.result():
                        active_hosts.append(futures[future])
            active_hosts.sort(key=lambda value: ipaddress.ip_address(value))
            
        except Exception as e:
            ColorPrinter.error(f"Error discovering hosts: {str(e)}")
        
        return active_hosts
    
    @staticmethod
    def _ping_host(ip):
        """Ping a single host"""
        try:
            # Use ping command
            ping_args = ['ping', '-c', '1', '-W', '1', ip]
            if sys.platform == 'darwin':
                ping_args = ['ping', '-c', '1', '-W', '1000', ip]
            result = subprocess.run(
                ping_args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=2
            )
            return result.returncode == 0
        except Exception:
            return False
    
    @staticmethod
    def whois_lookup(domain):
        """Perform WHOIS lookup
        
        Args:
            domain: Domain name
        
        Returns:
            Dictionary of WHOIS information
        """
        try:
            import whois
            info = whois.whois(domain)
            
            return {
                'Domain': info.domain,
                'Registrar': getattr(info, 'registrar', 'N/A'),
                'Created': getattr(info, 'creation_date', 'N/A'),
                'Expires': getattr(info, 'expiration_date', 'N/A'),
                'Name Servers': getattr(info, 'name_servers', 'N/A'),
            }
        except Exception as e:
            ColorPrinter.warning(f"WHOIS lookup failed: {str(e)}")
            return None


class DNSEnum:
    """DNS enumeration tools"""
    
    @staticmethod
    def enumerate(domain, record_type='A'):
        """Enumerate DNS records
        
        Args:
            domain: Domain name
            record_type: DNS record type (A, MX, NS, TXT, CNAME, SOA)
        
        Returns:
            List of DNS records
        """
        try:
            import dns.resolver
            
            results = []
            answers = dns.resolver.resolve(domain, record_type)
            
            for rdata in answers:
                results.append(str(rdata))
            
            return results
        
        except Exception as e:
            ColorPrinter.warning(f"DNS enumeration failed: {str(e)}")
            return []
    
    @staticmethod
    def reverse_dns_lookup(ip):
        """Reverse DNS lookup
        
        Args:
            ip: IP address
        
        Returns:
            Hostname associated with IP
        """
        try:
            hostname = socket.gethostbyaddr(ip)[0]
            return hostname
        except (socket.herror, socket.gaierror, TimeoutError):
            return "Unknown"
