"""
Create Host Step

Creates or updates host entries in Ansible Automation Controller (AAP 2.7+)
inventory via Platform Gateway using OAuth2 authentication.
"""

from base_steps_syncpack.steps.QueryREST import QueryREST
from ipaascore import parameter_types
import json
import requests
from ansible_aap_syncpack.util.common_parameters import (
    gateway_url,
    oauth_token,
    aap_username,
    aap_password,
    inventory_id,
    use_gateway,
    api_version,
    verify_ssl,
)
from ansible_aap_syncpack.util.oauth_helper import OAuth2TokenManager, get_api_url


class CreateHost(QueryREST):
    """Create or update hosts in AAP inventory"""
    
    def __init__(self):
        super(CreateHost, self).__init__()
        self.friendly_name = "Create Host"
        self.description = "Create or update host in Ansible Automation Controller inventory (AAP 2.7+)"
        self.version = "2.0.0"
        
        del self.parameters["relative_url"]
        self.new_step_parameter(
            name="relative_url",
            param_type=parameter_types.StringParameterLong()
        )
        
        del self.parameters["payload"]
        self.new_step_parameter(
            name="payload",
            param_type=parameter_types.StringParameterLong()
        )
        
        self.new_step_parameter(
            name="host_name",
            description="Hostname to create in inventory",
            required=True,
            param_type=parameter_types.StringParameterLong(),
        )
        
        self.new_step_parameter(
            name="host_description",
            description="Optional description for the host",
            required=False,
            default_value="",
            param_type=parameter_types.StringParameterLong(),
        )
        
        self.new_step_parameter(
            name="host_variables",
            description="JSON string of host variables",
            required=False,
            default_value="{}",
            param_type=parameter_types.StringParameterLong(),
        )
        
        # Add AAP 2.7 specific parameters
        self.add_step_parameter_from_object(gateway_url)
        self.add_step_parameter_from_object(oauth_token)
        self.add_step_parameter_from_object(aap_username)
        self.add_step_parameter_from_object(aap_password)
        self.add_step_parameter_from_object(inventory_id)
        self.add_step_parameter_from_object(use_gateway)
        self.add_step_parameter_from_object(api_version)
        self.add_step_parameter_from_object(verify_ssl)
        
        self.token_manager = None

    def _get_oauth_token(self):
        """Get or refresh OAuth2 token for API authentication"""
        token = self.get_parameter("oauth_token")
        
        if token:
            return token
        
        gateway = self.get_parameter("gateway_url")
        username = self.get_parameter("aap_username")
        password = self.get_parameter("aap_password")
        ssl_verify = self.get_parameter("verify_ssl") == "true"
        
        if not username or not password:
            raise ValueError("OAuth token not provided and no credentials available")
        
        if not self.token_manager:
            self.token_manager = OAuth2TokenManager(
                gateway_url=gateway,
                username=username,
                password=password,
                verify_ssl=ssl_verify,
                logger=self.logger
            )
        
        return self.token_manager.get_token()

    def execute(self):
        """Create host in AAP inventory"""
        # Get OAuth2 token
        oauth_token_value = self._get_oauth_token()
        
        # Get parameters
        inv_id = self.get_parameter("inventory_id")
        hostname = self.get_parameter("host_name")
        description = self.get_parameter("host_description")
        variables = self.get_parameter("host_variables")
        
        if not inv_id:
            raise ValueError("inventory_id is required")
        
        if not hostname:
            raise ValueError("host_name is required")
        
        self.logger.info(f"Creating host '{hostname}' in inventory {inv_id}")
        
        # Build API URL
        gateway = self.get_parameter("gateway_url")
        use_gw = self.get_parameter("use_gateway") == "enabled"
        version = self.get_parameter("api_version")
        
        endpoint = f"inventories/{inv_id}/hosts/"
        host_url = get_api_url(gateway, endpoint, use_gw, version)
        
        self.logger.info(f"Create host URL: {host_url}")
        
        # Build payload
        try:
            variables_dict = json.loads(variables) if variables else {}
        except json.JSONDecodeError:
            self.logger.warning("Invalid JSON in host_variables, using empty dict")
            variables_dict = {}
        
        payload_data = {
            "name": hostname,
            "description": description,
            "enabled": True,
            "variables": variables_dict
        }
        
        # Set parameters
        relative_url = self.parameters.get("relative_url")
        relative_url.value = host_url
        
        payload = self.parameters.get("payload")
        payload.value = json.dumps(payload_data)
        
        # Set OAuth2 authentication headers
        if not hasattr(self, 'headers'):
            self.headers = {}
        self.headers['Authorization'] = f'Bearer {oauth_token_value}'
        self.headers['Content-Type'] = 'application/json'
        
        # Execute API call
        try:
            super(CreateHost, self).execute()
            response = self.get_current_saved_data()
            
            if not response or 'id' not in response:
                self.logger.error(f"Invalid response from host creation: {response}")
                raise RuntimeError("Host creation did not return a valid host ID")
            
            self.logger.info(f"Successfully created host ID: {response['id']}")
            
            self.save_data_for_next_step({
                "host_id": response["id"],
                "host_name": hostname,
                "inventory_id": inv_id
            })
            
        except Exception as e:
            self.logger.error(f"Failed to create host: {str(e)}")
            raise
