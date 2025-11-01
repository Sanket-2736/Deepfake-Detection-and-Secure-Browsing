import docker
import re
from datetime import datetime
import requests
from urllib.parse import urlparse

class SecureBrowserManager:
    """
    Manages disposable Docker containers for secure browsing
    """
    
    def __init__(self):
        try:
            self.docker_client = docker.from_env()
        except Exception as e:
            print(f"Warning: Docker not available: {e}")
            self.docker_client = None
    
    def is_docker_available(self):
        """Check if Docker is available"""
        return self.docker_client is not None
    
    def analyze_url(self, url):
        """
        Analyze URL for suspicious indicators
        Returns threat level and indicators
        """
        threat_level = 'safe'
        indicators = []
        
        # Parse URL
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            path = parsed.path.lower()
        except:
            return 'dangerous', ['Invalid URL format']
        
        # Check for suspicious domains
        suspicious_domains = ['bit.ly', 'tinyurl.com', 'short.link']
        if any(sd in domain for sd in suspicious_domains):
            threat_level = 'suspicious'
            indicators.append('URL shortener detected')
        
        # Check for suspicious patterns in path
        suspicious_patterns = ['/download', '/exec', '/install', '/run']
        if any(sp in path for sp in suspicious_patterns):
            threat_level = 'suspicious'
            indicators.append('Suspicious path detected')
        
        # Check for IP addresses (direct IP access)
        ip_pattern = r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b'
        if re.search(ip_pattern, domain):
            threat_level = 'suspicious'
            indicators.append('Direct IP access detected')
        
        # Check for suspicious ports
        if ':' in domain and not domain.endswith(':80') and not domain.endswith(':443'):
            threat_level = 'suspicious'
            indicators.append('Non-standard port detected')
        
        # Check HTTPS
        if not url.startswith('https://'):
            threat_level = 'suspicious' if threat_level == 'safe' else threat_level
            indicators.append('Non-HTTPS connection')
        
        # Try to fetch URL and check response
        try:
            response = requests.get(url, timeout=5, allow_redirects=False)
            if response.status_code == 302 or response.status_code == 301:
                indicators.append('Redirect detected')
                threat_level = 'suspicious' if threat_level == 'safe' else threat_level
        except:
            indicators.append('URL not reachable')
        
        # Determine malware risk (mock check)
        malware_keywords = ['malware', 'virus', 'trojan', 'phishing']
        if any(kw in url.lower() for kw in malware_keywords):
            threat_level = 'dangerous'
            indicators.append('Potential malware detected')
        
        return threat_level, indicators
    
    def create_browser_container(self, url):
        """
        Create a disposable browser container for secure browsing
        Returns container ID or None if Docker is not available
        """
        if not self.is_docker_available():
            return None
        
        try:
            # Use selenium/standalone-chrome for secure browsing
            container = self.docker_client.containers.run(
                image='selenium/standalone-chrome:latest',
                detach=True,
                remove=True,  # Auto-remove when stopped
                network_disabled=False,
                cap_drop=['ALL'],  # Drop all capabilities
                security_opt=['no-new-privileges:true'],
                shm_size='2g',
                environment={
                    'HUB_HOST': 'localhost',
                    'HUB_PORT': '4444'
                }
            )
            
            return container.id
        except Exception as e:
            print(f"Error creating container: {e}")
            return None
    
    def stop_container(self, container_id):
        """Stop and remove a container"""
        if not self.is_docker_available():
            return False
        
        try:
            container = self.docker_client.containers.get(container_id)
            container.stop()
            container.remove()
            return True
        except:
            return False
    
    def get_container_status(self, container_id):
        """Get status of a container"""
        if not self.is_docker_available():
            return 'unknown'
        
        try:
            container = self.docker_client.containers.get(container_id)
            return container.status
        except:
            return 'not_found'

# Global browser manager instance
browser_manager = SecureBrowserManager()

