"""
OAuth2 Token Manager for AAP 2.7

Handles OAuth2 token lifecycle management for Red Hat Ansible Automation Platform 2.7+
including token acquisition, caching, refresh, and revocation.
"""

from datetime import datetime, timedelta
import requests
import logging
from typing import Optional, Dict


class OAuth2TokenManager:
    """Manages OAuth2 token lifecycle for AAP 2.7"""
    
    def __init__(self, gateway_url: str, username: Optional[str] = None, 
                 password: Optional[str] = None, token: Optional[str] = None,
                 verify_ssl: bool = True, logger: Optional[logging.Logger] = None):
        """
        Initialize OAuth2 Token Manager
        
        Args:
            gateway_url: AAP Platform Gateway URL
            username: AAP username (for token generation)
            password: AAP password (for token generation)
            token: Pre-existing OAuth2 token
            verify_ssl: Whether to verify SSL certificates
            logger: Logger instance for logging
        """
        self.gateway_url = gateway_url.rstrip('/')
        self.username = username
        self.password = password
        self._token = token
        self._token_expiry = None
        self._token_endpoint = f"{self.gateway_url}/api/gateway/v1/tokens/"
        self.verify_ssl = verify_ssl
        self.logger = logger or logging.getLogger(__name__)
    
    def get_token(self, force_refresh: bool = False) -> str:
        """
        Get valid OAuth2 token, refreshing if needed
        
        Args:
            force_refresh: Force obtaining a new token even if current one is valid
            
        Returns:
            Valid OAuth2 token string
            
        Raises:
            ValueError: If no token or credentials available
            RuntimeError: If token acquisition fails
        """
        # Return existing token if valid
        if self._token and not force_refresh:
            if self._token_expiry and datetime.now() < self._token_expiry:
                self.logger.debug("Using cached OAuth2 token")
                return self._token
        
        # Use existing token if provided
        if self._token:
            self.logger.debug("Using provided OAuth2 token")
            return self._token
        
        # Obtain new token using credentials
        if self.username and self.password:
            self.logger.info("Obtaining new OAuth2 token from AAP Gateway")
            return self._obtain_token()
        
        raise ValueError("No valid token or credentials available for authentication")
    
    def _obtain_token(self) -> str:
        """
        Obtain a new OAuth2 token from AAP Gateway
        
        Returns:
            New OAuth2 token string
            
        Raises:
            RuntimeError: If token acquisition fails
        """
        try:
            response = requests.post(
                self._token_endpoint,
                auth=(self.username, self.password),
                json={
                    "description": "SL1 Ansible Integration Token",
                    "application": None,
                    "scope": "write"
                },
                verify=self.verify_ssl,
                timeout=30
            )
            
            response.raise_for_status()
            
            if response.status_code == 201:
                data = response.json()
                self._token = data['token']
                # AAP tokens typically expire in 365 days by default
                # Refresh 1 day before expiry as a safety margin
                self._token_expiry = datetime.now() + timedelta(days=364)
                self.logger.info(f"Successfully obtained OAuth2 token (expires: {self._token_expiry})")
                return self._token
            else:
                raise RuntimeError(f"Unexpected status code: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to obtain OAuth2 token: {str(e)}")
            raise RuntimeError(f"Failed to authenticate with AAP Gateway: {str(e)}")
    
    def revoke_token(self, token: Optional[str] = None) -> bool:
        """
        Revoke an OAuth2 token
        
        Args:
            token: Token to revoke (defaults to current token)
            
        Returns:
            True if revocation successful, False otherwise
        """
        token_to_revoke = token or self._token
        if not token_to_revoke:
            self.logger.warning("No token to revoke")
            return False
        
        try:
            # Get the token ID from the token list first
            list_url = f"{self.gateway_url}/api/gateway/v1/tokens/"
            headers = {'Authorization': f'Bearer {token_to_revoke}'}
            
            response = requests.get(
                list_url,
                headers=headers,
                verify=self.verify_ssl,
                timeout=30
            )
            
            if response.status_code == 200:
                tokens = response.json().get('results', [])
                # Find our token
                for token_obj in tokens:
                    if token_obj.get('token') == token_to_revoke:
                        token_id = token_obj.get('id')
                        if token_id:
                            revoke_url = f"{self.gateway_url}/api/gateway/v1/tokens/{token_id}/"
                            delete_response = requests.delete(
                                revoke_url,
                                headers=headers,
                                verify=self.verify_ssl,
                                timeout=30
                            )
                            
                            if delete_response.status_code in [204, 404]:
                                self._token = None
                                self._token_expiry = None
                                self.logger.info("Token successfully revoked")
                                return True
            
            return False
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to revoke token: {str(e)}")
            return False
    
    def get_auth_headers(self) -> Dict[str, str]:
        """
        Get authentication headers with valid token
        
        Returns:
            Dictionary of HTTP headers with Authorization and Content-Type
        """
        token = self.get_token()
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }


def get_api_url(base_url: str, endpoint: str, use_gateway: bool = True, 
                api_version: str = "v2") -> str:
    """
    Construct proper API URL for AAP 2.7
    
    Args:
        base_url: Gateway or controller base URL
        endpoint: API endpoint (e.g., 'job_templates/5/launch/')
        use_gateway: Whether to route through gateway (default True for AAP 2.7)
        api_version: API version (default v2)
    
    Returns:
        Complete API URL
    """
    base_url = base_url.rstrip('/')
    endpoint = endpoint.lstrip('/')
    
    if use_gateway:
        # AAP 2.7 Gateway routing
        return f"{base_url}/api/controller/{api_version}/{endpoint}"
    else:
        # Direct controller access (legacy/fallback)
        return f"{base_url}/api/{api_version}/{endpoint}"


def migrate_basic_auth_to_token(base_url: str, username: str, password: str,
                                verify_ssl: bool = True, logger: Optional[logging.Logger] = None) -> str:
    """
    Helper to migrate from basic auth to OAuth2 token
    
    Args:
        base_url: Gateway URL
        username: AAP username
        password: AAP password
        verify_ssl: Whether to verify SSL certificates
        logger: Optional logger instance
    
    Returns:
        OAuth2 token string
    """
    manager = OAuth2TokenManager(base_url, username, password, verify_ssl=verify_ssl, logger=logger)
    return manager.get_token()
