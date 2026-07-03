"""
Ansible Controller Provision Step

Launches job templates in Ansible Automation Controller (AAP 2.7+)
via Platform Gateway using OAuth2 authentication.
"""

from base_steps_syncpack.steps.QueryREST import QueryREST
from ipaascore import parameter_types
import json
import requests
from sl1_notifications_base.util.SL1Event import SL1Event
from sl1_notifications_base.util.common_parameters import event_details_param
from ansible_aap_syncpack.util.common_parameters import (
    gateway_url,
    oauth_token,
    aap_username,
    aap_password,
    credential_id,
    use_gateway,
    api_version,
    verify_ssl,
    token_refresh_enabled,
)
from ansible_aap_syncpack.util.oauth_helper import OAuth2TokenManager, get_api_url


class AnsibleControllerProvision(QueryREST):
    """Launch Ansible job templates via AAP 2.7 Platform Gateway"""
    
    def __init__(self):
        super(AnsibleControllerProvision, self).__init__()
        self.friendly_name = "Ansible Controller Provision"
        self.description = "Ansible Automation Controller Provisioning For Launching Job Template (AAP 2.7+)"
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
            name="add_template",
            description="Jinja2 Template used for showing event details on Ansible.",
            required=True,
            default_value="",
            param_type=parameter_types.JINJA2Parameter(),
        )
        
        # Add AAP 2.7 specific parameters
        self.add_step_parameter_from_object(gateway_url)
        self.add_step_parameter_from_object(oauth_token)
        self.add_step_parameter_from_object(aap_username)
        self.add_step_parameter_from_object(aap_password)
        self.add_step_parameter_from_object(use_gateway)
        self.add_step_parameter_from_object(api_version)
        self.add_step_parameter_from_object(verify_ssl)
        self.add_step_parameter_from_object(token_refresh_enabled)
        
        # Original parameters
        self.event_details = dict()
        self.add_step_parameter_from_object(event_details_param)
        self.add_step_parameter_from_object(credential_id)
        
        # Initialize token manager
        self.token_manager = None

    def _get_oauth_token(self):
        """Get or refresh OAuth2 token for API authentication"""
        token = self.get_parameter("oauth_token")
        
        if token:
            self.logger.info("Using provided OAuth2 token")
            return token
        
        # Generate token using credentials
        gateway = self.get_parameter("gateway_url")
        username = self.get_parameter("aap_username")
        password = self.get_parameter("aap_password")
        ssl_verify = self.get_parameter("verify_ssl") == "true"
        
        if not username or not password:
            raise ValueError("OAuth token not provided and no credentials available for token generation")
        
        if not self.token_manager:
            self.token_manager = OAuth2TokenManager(
                gateway_url=gateway,
                username=username,
                password=password,
                verify_ssl=ssl_verify,
                logger=self.logger
            )
        
        try:
            token = self.token_manager.get_token()
            self.logger.info("Successfully obtained OAuth2 token")
            return token
        except Exception as e:
            self.logger.error(f"Failed to obtain OAuth2 token: {str(e)}")
            raise RuntimeError(f"Authentication failed: {str(e)}")

    def _build_api_url(self, endpoint):
        """Build proper API URL based on gateway usage setting"""
        gateway = self.get_parameter("gateway_url")
        use_gw = self.get_parameter("use_gateway") == "enabled"
        version = self.get_parameter("api_version")
        
        return get_api_url(
            base_url=gateway,
            endpoint=endpoint,
            use_gateway=use_gw,
            api_version=version
        )

    def execute(self):
        """Launch Ansible job template via AAP 2.7 Gateway"""
        # Obtain OAuth2 token
        try:
            oauth_token_value = self._get_oauth_token()
        except Exception as e:
            self.logger.error(f"Authentication failed: {str(e)}")
            raise RuntimeError(f"Failed to authenticate with AAP Gateway: {str(e)}")
        
        # Process event details
        self.event_details = self.get_parameter(event_details_param.name)
        payload = self.parameters.get("payload")
        message_template = self.get_parameter("add_template")
        cred_id = self.get_parameter("credential_id")
        message_template_json = json.dumps(message_template)
        event = SL1Event(self.event_details)
        sl1_event_id = self.event_details["%e"]
        
        custom_description = json.loads(
            event.generate_payload(
                template=message_template_json, 
                logger=self.logger
            )["template_result"]
        )

        self.logger.info(f"Custom Description: {custom_description}")

        # Build custom description text
        custom_desc_text = ""
        if "blocks" in custom_description and len(custom_description["blocks"]) > 0:
            if "fields" in custom_description["blocks"][0]:
                for field in custom_description["blocks"][0]["fields"]:
                    custom_desc_text = custom_desc_text + field["text"] + " "

        # Get previous step data
        previous_step_data = self.join_previous_step_data()
        self.logger.info(f"Previous step data: {previous_step_data}")

        # Build payload
        payload_value = {
            "extra_vars": {"custom_variables": custom_desc_text},
            "inventory": previous_step_data.get("inventory_id"),
            "credential": cred_id,
        }
        self.logger.flow(f"Payload: {payload_value}")
        
        # Build API URL
        template_id = previous_step_data.get("template_id")
        if not template_id:
            raise RuntimeError("template_id not found in previous step data")
        
        endpoint = f"job_templates/{template_id}/launch/"
        api_url = self._build_api_url(endpoint)
        self.logger.info(f"Job template launch URL: {api_url}")
        
        relative_url = self.parameters.get("relative_url")
        relative_url.value = api_url
        payload.value = json.dumps(payload_value)
        
        # Set OAuth2 authentication headers
        if not hasattr(self, 'headers'):
            self.headers = {}
        self.headers['Authorization'] = f'Bearer {oauth_token_value}'
        self.headers['Content-Type'] = 'application/json'
        
        # Execute API call
        try:
            super(AnsibleControllerProvision, self).execute()
            response = self.get_current_saved_data()
            
            if not response or 'id' not in response:
                self.logger.error(f"Invalid response from job launch: {response}")
                raise RuntimeError("Job launch did not return a valid job ID")
            
            self.logger.info(f"Successfully launched job ID: {response['id']}")
            
            self.save_data_for_next_step({
                "job_id": response["id"],
                "sl1_event_id": sl1_event_id
            })
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                self.logger.error("Authentication failed - token may be expired or invalid")
                
                # Attempt token refresh if enabled
                if self.get_parameter("token_refresh_enabled") == "true":
                    try:
                        self.logger.info("Attempting to refresh OAuth2 token...")
                        oauth_token_value = self._get_oauth_token()
                        self.headers['Authorization'] = f'Bearer {oauth_token_value}'
                        
                        # Retry request
                        super(AnsibleControllerProvision, self).execute()
                        response = self.get_current_saved_data()
                        self.save_data_for_next_step({
                            "job_id": response["id"],
                            "sl1_event_id": sl1_event_id
                        })
                        return
                    except Exception as retry_error:
                        self.logger.error(f"Token refresh retry failed: {str(retry_error)}")
                        raise
                else:
                    raise
            elif e.response.status_code == 404:
                self.logger.error(f"Job template not found: {endpoint}")
                raise RuntimeError(f"Job template with ID {template_id} not found")
            else:
                self.logger.error(f"HTTP error: {e.response.status_code} - {e.response.text}")
                raise
        except Exception as e:
            self.logger.error(f"Failed to launch job template: {str(e)}")
            raise
