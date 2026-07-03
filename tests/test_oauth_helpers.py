"""
Sample tests for Ansible AAP 2.0.0 SyncPack

These are example tests demonstrating the testing approach.
Actual tests would require a real AAP 2.7 environment or mocking.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from ansible_aap_syncpack.util.oauth_helper import OAuth2TokenManager, get_api_url


class TestOAuth2TokenManager:
    """Test OAuth2 token management"""
    
    def test_init_with_token(self):
        """Test initialization with existing token"""
        manager = OAuth2TokenManager(
            gateway_url="https://gateway.example.com",
            token="test-token"
        )
        assert manager._token == "test-token"
        assert manager.gateway_url == "https://gateway.example.com"
    
    def test_init_with_credentials(self):
        """Test initialization with username/password"""
        manager = OAuth2TokenManager(
            gateway_url="https://gateway.example.com",
            username="admin",
            password="password"
        )
        assert manager.username == "admin"
        assert manager.password == "password"
    
    def test_get_token_with_existing(self):
        """Test getting existing token"""
        manager = OAuth2TokenManager(
            gateway_url="https://gateway.example.com",
            token="test-token"
        )
        token = manager.get_token()
        assert token == "test-token"
    
    @patch('requests.post')
    def test_obtain_token_success(self, mock_post):
        """Test successful token acquisition"""
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"token": "new-token"}
        mock_post.return_value = mock_response
        
        manager = OAuth2TokenManager(
            gateway_url="https://gateway.example.com",
            username="admin",
            password="password"
        )
        
        token = manager._obtain_token()
        assert token == "new-token"
        assert manager._token == "new-token"
    
    @patch('requests.post')
    def test_obtain_token_failure(self, mock_post):
        """Test failed token acquisition"""
        mock_post.side_effect = Exception("Connection failed")
        
        manager = OAuth2TokenManager(
            gateway_url="https://gateway.example.com",
            username="admin",
            password="password"
        )
        
        with pytest.raises(RuntimeError):
            manager._obtain_token()
    
    def test_get_auth_headers(self):
        """Test authentication header generation"""
        manager = OAuth2TokenManager(
            gateway_url="https://gateway.example.com",
            token="test-token"
        )
        
        headers = manager.get_auth_headers()
        assert headers['Authorization'] == 'Bearer test-token'
        assert headers['Content-Type'] == 'application/json'


class TestAPIHelpers:
    """Test API helper functions"""
    
    def test_get_api_url_with_gateway(self):
        """Test API URL construction with gateway"""
        url = get_api_url(
            base_url="https://gateway.example.com",
            endpoint="job_templates/5/launch/",
            use_gateway=True
        )
        assert url == "https://gateway.example.com/api/controller/v2/job_templates/5/launch/"
    
    def test_get_api_url_without_gateway(self):
        """Test API URL construction without gateway"""
        url = get_api_url(
            base_url="https://controller.example.com",
            endpoint="job_templates/5/launch/",
            use_gateway=False
        )
        assert url == "https://controller.example.com/api/v2/job_templates/5/launch/"
    
    def test_get_api_url_strips_trailing_slash(self):
        """Test URL construction strips trailing slashes"""
        url = get_api_url(
            base_url="https://gateway.example.com/",
            endpoint="/job_templates/5/",
            use_gateway=True
        )
        assert url == "https://gateway.example.com/api/controller/v2/job_templates/5/"
    
    def test_get_api_url_custom_version(self):
        """Test API URL with custom version"""
        url = get_api_url(
            base_url="https://gateway.example.com",
            endpoint="jobs/42/",
            use_gateway=True,
            api_version="v3"
        )
        assert url == "https://gateway.example.com/api/controller/v3/jobs/42/"


class TestCommonParameters:
    """Test common parameter definitions"""
    
    def test_gateway_url_parameter(self):
        """Test gateway_url parameter definition"""
        from ansible_aap_syncpack.util.common_parameters import gateway_url
        
        assert gateway_url.name == "gateway_url"
        assert gateway_url.required == True
    
    def test_oauth_token_parameter(self):
        """Test oauth_token parameter definition"""
        from ansible_aap_syncpack.util.common_parameters import oauth_token
        
        assert oauth_token.name == "oauth_token"
        assert oauth_token.required == False
    
    def test_use_gateway_parameter(self):
        """Test use_gateway parameter definition"""
        from ansible_aap_syncpack.util.common_parameters import use_gateway
        
        assert use_gateway.name == "use_gateway"
        assert use_gateway.default_value == "enabled"


class TestAppDefinitions:
    """Test application definition JSONs"""
    
    def test_controller_app_definition(self):
        """Test controller app definition structure"""
        with open("ansible_aap_syncpack/apps/call_playbook_from_ansible_controller.json") as f:
            app_def = json.load(f)
        
        assert app_def["app_name"] == "call_playbook_from_ansible_controller"
        assert app_def["app_version"] == "2.0.0"
        assert len(app_def["steps"]) == 2
        assert "oauth2" in app_def["tags"]
    
    def test_job_status_app_definition(self):
        """Test job status app definition structure"""
        with open("ansible_aap_syncpack/apps/ansible_job_status.json") as f:
            app_def = json.load(f)
        
        assert app_def["app_name"] == "ansible_job_status"
        assert app_def["app_version"] == "2.0.0"
        assert app_def["metadata"]["aap_version"] == "2.7+"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
