"""
Get Ansible Job Status Step

Retrieves job status from Ansible Automation Controller (AAP 2.7+)
via Platform Gateway using OAuth2 authentication.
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
    use_gateway,
    api_version,
    verify_ssl,
)
from ansible_aap_syncpack.util.oauth_helper import OAuth2TokenManager, get_api_url


class GetAnsibleJobStatus(QueryREST):
    """Query Ansible job status via AAP 2.7 Platform Gateway"""
    
    def __init__(self):
        super(GetAnsibleJobStatus, self).__init__()
        self.friendly_name = "Get Ansible Job Status"
        self.description = "Retrieve job status from Ansible Automation Controller (AAP 2.7+)"
        self.version = "2.0.0"
        
        del self.parameters["relative_url"]
        self.new_step_parameter(
            name="relative_url",
            param_type=parameter_types.StringParameterLong()
        )
        
        # Add AAP 2.7 specific parameters
        self.add_step_parameter_from_object(gateway_url)
        self.add_step_parameter_from_object(oauth_token)
        self.add_step_parameter_from_object(aap_username)
        self.add_step_parameter_from_object(aap_password)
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
        """Query job status from AAP 2.7"""
        # Get OAuth2 token
        oauth_token_value = self._get_oauth_token()
        
        # Get job ID from previous step
        previous_step_data = self.join_previous_step_data()
        job_id = previous_step_data.get("job_id")
        
        if not job_id:
            raise RuntimeError("job_id not found in previous step data")
        
        self.logger.info(f"Querying status for job ID: {job_id}")
        
        # Build API URL
        gateway = self.get_parameter("gateway_url")
        use_gw = self.get_parameter("use_gateway") == "enabled"
        version = self.get_parameter("api_version")
        
        endpoint = f"jobs/{job_id}/"
        job_url = get_api_url(gateway, endpoint, use_gw, version)
        
        self.logger.info(f"Job status URL: {job_url}")
        
        # Set URL parameter
        relative_url = self.parameters.get("relative_url")
        relative_url.value = job_url
        
        # Set OAuth2 authentication headers
        if not hasattr(self, 'headers'):
            self.headers = {}
        self.headers['Authorization'] = f'Bearer {oauth_token_value}'
        self.headers['Content-Type'] = 'application/json'
        
        # Execute API call
        try:
            super(GetAnsibleJobStatus, self).execute()
            response = self.get_current_saved_data()
            
            if not response:
                raise RuntimeError("No response data received from job status query")
            
            job_status = response.get("status")
            self.logger.info(f"Job {job_id} status: {job_status}")
            
            # Save status for next step
            self.save_data_for_next_step({
                "job_id": job_id,
                "status": job_status,
                "failed": response.get("failed", False),
                "finished": response.get("finished"),
                "result_stdout": response.get("result_stdout", ""),
                "sl1_event_id": previous_step_data.get("sl1_event_id")
            })
            
        except Exception as e:
            self.logger.error(f"Failed to query job status: {str(e)}")
            raise
