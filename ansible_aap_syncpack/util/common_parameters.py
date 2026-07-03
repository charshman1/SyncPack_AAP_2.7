"""
Common Parameters for AAP 2.7 SyncPack

Defines reusable step parameters for all AAP integration steps,
including OAuth2 authentication and gateway routing parameters.
"""

from ipaascore import parameter_types
from ipaascore.parameters import StepParameter


# AAP Gateway Parameters
gateway_url = StepParameter(
    name="gateway_url",
    description="Ansible Automation Platform Gateway URL (e.g., https://gateway.example.com)",
    required=True,
    param_type=parameter_types.StringParameterLong(),
)

# OAuth2 Authentication Parameters
oauth_token = StepParameter(
    name="oauth_token",
    description="OAuth2 Bearer token for API authentication (leave empty to generate from credentials)",
    required=False,
    default_value=None,
    param_type=parameter_types.StringParameterLong(password=True),
)

# AAP Credentials (for token generation)
aap_username = StepParameter(
    name="aap_username",
    description="AAP username for OAuth2 token generation",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

aap_password = StepParameter(
    name="aap_password",
    description="AAP password for OAuth2 token generation",
    required=False,
    default_value=None,
    param_type=parameter_types.StringParameterShort(password=True),
)

# Gateway Routing Parameters
use_gateway = StepParameter(
    name="use_gateway",
    description="Route API calls through Platform Gateway (recommended for AAP 2.7+)",
    required=True,
    default_value="enabled",
    param_type=parameter_types.SelectStaticRadioParameter(
        options=["enabled", "disabled"]
    ),
)

api_version = StepParameter(
    name="api_version",
    description="Controller API version",
    required=False,
    default_value="v2",
    param_type=parameter_types.StringParameterShort(),
)

# SSL/TLS Parameters
verify_ssl = StepParameter(
    name="verify_ssl",
    description="Verify SSL certificates for HTTPS connections",
    required=True,
    default_value="true",
    param_type=parameter_types.SelectStaticRadioParameter(
        options=["true", "false"]
    ),
)

# Ansible Controller Resource Parameters
org_id = StepParameter(
    name="org_id",
    description="Ansible Organization ID",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

template_id = StepParameter(
    name="template_id",
    description="Ansible Job Template ID for launching jobs",
    required=True,
    param_type=parameter_types.StringParameterLong(),
)

credential_id = StepParameter(
    name="credential_id",
    description="Ansible Credentials ID for launching jobs",
    required=False,
    default_value=None,
    param_type=parameter_types.StringParameterShort(password=True),
)

inventory_id = StepParameter(
    name="inventory_id",
    description="Ansible Inventory ID for launching jobs",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

inventory_name = StepParameter(
    name="inventory_name",
    description="Ansible Inventory Name",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

project_id = StepParameter(
    name="project_id",
    description="Ansible Project ID",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

playbook = StepParameter(
    name="playbook",
    description="Ansible Playbook Name",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

template_name = StepParameter(
    name="template_name",
    description="Ansible Template Name",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

# SSH Parameters (for CLI execution mode)
ssh_username = StepParameter(
    name="ssh_username",
    description="SSH Username for direct CLI execution",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

ssh_password = StepParameter(
    name="ssh_password",
    description="SSH Host Password for direct CLI execution",
    required=False,
    default_value=None,
    param_type=parameter_types.StringParameterShort(password=True),
)

ssh_host = StepParameter(
    name="ssh_host",
    description="SSH hostname for direct CLI execution",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

ssh_pem = StepParameter(
    name="ssh_pem",
    description="SSH PEM key value for direct CLI execution",
    required=False,
    default_value=None,
    param_type=parameter_types.StringParameterLong(password=True),
)

host_name = StepParameter(
    name="host_name",
    description="Ansible hostname",
    required=False,
    param_type=parameter_types.StringParameterLong(),
)

host_name_status = StepParameter(
    name="host_name_status",
    description="Use custom host name input (enabled) or extract from event (disabled)",
    required=False,
    default_value="disabled",
    param_type=parameter_types.SelectStaticRadioParameter(
        options=["enabled", "disabled"]
    ),
)

ssh_pem_status = StepParameter(
    name="ssh_pem_status",
    description="Use PEM key authentication (enabled) or password (disabled)",
    required=False,
    default_value="disabled",
    param_type=parameter_types.SelectStaticRadioParameter(
        options=["enabled", "disabled"]
    ),
)

# Token Management Parameters
token_refresh_enabled = StepParameter(
    name="token_refresh_enabled",
    description="Automatically refresh OAuth2 token on expiry or 401 errors",
    required=False,
    default_value="true",
    param_type=parameter_types.SelectStaticRadioParameter(
        options=["true", "false"]
    ),
)

# Retry Parameters
max_retries = StepParameter(
    name="max_retries",
    description="Maximum number of retry attempts for failed API calls",
    required=False,
    default_value="3",
    param_type=parameter_types.StringParameterShort(),
)

retry_delay = StepParameter(
    name="retry_delay",
    description="Delay in seconds between retry attempts",
    required=False,
    default_value="5",
    param_type=parameter_types.StringParameterShort(),
)
