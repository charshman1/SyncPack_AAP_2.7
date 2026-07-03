# Ansible AAP 2.7 SyncPack

**Version:** 2.0.0  
**Compatible with:** Red Hat Ansible Automation Platform 2.7+  
**Authentication:** OAuth2 Bearer Tokens via Platform Gateway

## Overview

The Ansible AAP 2.7 SyncPack enables seamless integration between ScienceLogic SL1 and Red Hat Ansible Automation Platform 2.7+. This SyncPack provides automated workflows for launching job templates, monitoring job status, managing inventory hosts, and executing playbooks through the AAP Platform Gateway using OAuth2 authentication.

### Key Features

- **OAuth2 Authentication:** Secure authentication via AAP Platform Gateway tokens
- **Platform Gateway Routing:** API calls routed through AAP 2.7+ gateway architecture
- **Automated Token Management:** Automatic token acquisition, caching, and refresh
- **Job Template Execution:** Launch and monitor Ansible job templates
- **Inventory Management:** Create and update hosts in AAP inventories
- **CLI Playbook Execution:** Direct playbook execution via SSH (fallback mode)
- **Error Handling & Retry Logic:** Built-in retry mechanisms with exponential backoff
- **SSL/TLS Configuration:** Flexible SSL verification for different environments

## What's New in 2.0.0

This version is a **complete rewrite** for AAP 2.7+ compatibility:

### Breaking Changes from 1.0.x

1. **Authentication Method Changed**
   - Old: HTTP Basic Authentication
   - New: OAuth2 Bearer Tokens via `/api/gateway/v1/tokens/`

2. **API Endpoint Structure Changed**
   - Old: Direct Controller access (`/api/v2/`)
   - New: Gateway routing (`/api/controller/v2/`)

3. **Module Names Updated**
   - `AnsibleTowerProvision` → `AnsibleControllerProvision`
   - `ansible_url` → `gateway_url`
   - `ansible_username/password` → `aap_username/password`

4. **New Required Parameters**
   - `gateway_url`: AAP Platform Gateway URL
   - `oauth_token` OR (`aap_username` + `aap_password`)
   - `use_gateway`: Gateway routing toggle (default: enabled)

### Migration from 1.0.x

See the included migration documentation:
- `AAP_2.7_MIGRATION_GUIDE.md` - Comprehensive migration guide
- `AAP_2.7_QUICK_REFERENCE.md` - Quick reference for common changes
- `CODE_MIGRATION_EXAMPLE.md` - Before/after code examples

## Installation

### From Wheel Package

```bash
pip install ansible_aap_syncpack-2.0.0-py3-none-any.whl
```

### From Source

```bash
git clone https://github.com/sciencelogic/ansible-aap-syncpack.git
cd ansible-aap-syncpack
pip install .
```

### Development Installation

```bash
pip install -e ".[dev]"
```

## Requirements

- Python 3.8+
- Red Hat Ansible Automation Platform 2.7 or later
- ScienceLogic SL1 with Skylar Automation 3.4.0+
- Network access to AAP Platform Gateway

### Python Dependencies

- `base_steps_syncpack>=1.3.2`
- `jinja2>=3.0.0`
- `requests>=2.28.0`
- `sl1_notifications_base>=1.0.3`
- `oauthlib>=3.2.0`

## Configuration

### Sample Configuration

```json
{
  "gateway_url": "https://gateway.aap.example.com",
  "aap_username": "admin",
  "aap_password": "your-password",
  "use_gateway": "enabled",
  "verify_ssl": "true",
  "api_version": "v2",
  "token_refresh_enabled": "true"
}
```

### Authentication Options

#### Option 1: Pre-Generated OAuth2 Token

```json
{
  "gateway_url": "https://gateway.aap.example.com",
  "oauth_token": "your-oauth2-token-here",
  "use_gateway": "enabled"
}
```

#### Option 2: Automatic Token Generation

```json
{
  "gateway_url": "https://gateway.aap.example.com",
  "aap_username": "admin",
  "aap_password": "your-password",
  "use_gateway": "enabled",
  "token_refresh_enabled": "true"
}
```

### SSL Configuration

For production environments:
```json
{
  "verify_ssl": "true"
}
```

For development/testing (not recommended for production):
```json
{
  "verify_ssl": "false"
}
```

## Available Applications

### 1. Call Playbook From Ansible Controller

Launch job templates in Ansible Automation Controller.

**Required Parameters:**
- `gateway_url`: AAP Gateway URL
- `template_id`: Job template ID
- `use_gateway`: Enable gateway routing (recommended)

**Optional Parameters:**
- `oauth_token`: Pre-generated OAuth2 token
- `aap_username` + `aap_password`: For automatic token generation
- `credential_id`: Ansible credential ID
- `inventory_id`: Ansible inventory ID
- `verify_ssl`: SSL verification toggle

**Example Usage:**
```python
from ansible_aap_syncpack.steps.AnsibleControllerProvision import AnsibleControllerProvision

step = AnsibleControllerProvision()
step.parameters["gateway_url"].value = "https://gateway.aap.example.com"
step.parameters["template_id"].value = "5"
step.parameters["aap_username"].value = "admin"
step.parameters["aap_password"].value = "password"
step.execute()
```

### 2. Ansible Job Status

Query and monitor Ansible job execution status.

**Required Parameters:**
- `gateway_url`: AAP Gateway URL
- `use_gateway`: Enable gateway routing

**Returns:**
- Job status (pending, running, successful, failed)
- Job output
- Execution timestamps

### 3. Ansible Host Management

Create or update hosts in AAP inventories.

**Required Parameters:**
- `gateway_url`: AAP Gateway URL
- `inventory_id`: Target inventory ID
- `host_name`: Hostname to create/update

**Optional Parameters:**
- `host_description`: Host description
- `host_variables`: JSON string of host variables

### 4. Call Playbook From Ansible CLI

Direct playbook execution via SSH (fallback mode).

**Required Parameters:**
- `ssh_host`: Ansible control node hostname
- `ssh_username`: SSH username
- `playbook`: Playbook file path

**Optional Parameters:**
- `ssh_password` OR `ssh_pem`: Authentication method
- `extra_vars`: Additional playbook variables
- `inventory_file`: Custom inventory path

## Architecture

### OAuth2 Token Flow

```
1. SL1 → AAP Gateway: POST /api/gateway/v1/tokens/
   Headers: Basic Auth (username:password)
   Response: { "token": "abc123...", "id": 1 }

2. SL1 → AAP Gateway: POST /api/controller/v2/job_templates/5/launch/
   Headers: Authorization: Bearer abc123...
   Response: { "id": 42, "status": "pending" }

3. SL1 → AAP Gateway: GET /api/controller/v2/jobs/42/
   Headers: Authorization: Bearer abc123...
   Response: { "id": 42, "status": "successful" }
```

### API URL Construction

**Gateway Mode (AAP 2.7+):**
```
https://gateway.aap.example.com/api/controller/v2/job_templates/5/launch/
```

**Direct Mode (Legacy/Fallback):**
```
https://controller.aap.example.com/api/v2/job_templates/5/launch/
```

## Step Modules

### AnsibleControllerProvision

Launches job templates in AAP Controller.

**Key Features:**
- Automatic OAuth2 token management
- Gateway-aware API routing
- Template variable injection
- Automatic token refresh on 401 errors

**Step Flow:**
1. Obtain/refresh OAuth2 token
2. Process event details from SL1
3. Build job launch payload
4. POST to job template launch endpoint
5. Save job ID for status monitoring

### GetAnsibleJobStatus

Queries job execution status.

**Key Features:**
- Real-time status updates
- Job output retrieval
- Error detection and logging

**Status Values:**
- `pending`: Job queued
- `running`: Job executing
- `successful`: Job completed successfully
- `failed`: Job failed
- `error`: Job error
- `canceled`: Job canceled

### CreateHost

Manages inventory hosts.

**Key Features:**
- Create new hosts
- Update existing hosts
- Set host variables
- Enable/disable hosts

### ExecutePlaybookFromCLI

Direct playbook execution via SSH.

**Key Features:**
- SSH password or PEM key authentication
- Custom inventory support
- Extra variables injection
- Command output capture

## Utilities

### OAuth2TokenManager

Manages OAuth2 token lifecycle.

```python
from ansible_aap_syncpack.util.oauth_helper import OAuth2TokenManager

manager = OAuth2TokenManager(
    gateway_url="https://gateway.aap.example.com",
    username="admin",
    password="password",
    verify_ssl=True
)

token = manager.get_token()
headers = manager.get_auth_headers()
```

**Methods:**
- `get_token()`: Get valid token (with auto-refresh)
- `revoke_token()`: Revoke current token
- `get_auth_headers()`: Get HTTP headers with auth

### Helper Functions

```python
from ansible_aap_syncpack.util.oauth_helper import get_api_url

url = get_api_url(
    base_url="https://gateway.aap.example.com",
    endpoint="job_templates/5/launch/",
    use_gateway=True,
    api_version="v2"
)
# Returns: https://gateway.aap.example.com/api/controller/v2/job_templates/5/launch/
```

## Error Handling

### Common Errors

**401 Unauthorized:**
- Token expired or invalid
- Solution: Enable `token_refresh_enabled` for automatic refresh

**404 Not Found:**
- Invalid template/job/inventory ID
- Solution: Verify resource IDs in AAP UI

**403 Forbidden:**
- Insufficient permissions
- Solution: Check user role and RBAC settings in AAP

**SSL Certificate Error:**
- Self-signed certificates
- Solution: Set `verify_ssl: false` (dev only) or install CA cert

### Retry Logic

The SyncPack includes automatic retry with exponential backoff:

```python
max_retries = 3
retry_delay = 5  # seconds
# Retries at: 5s, 10s, 20s
```

## Testing

### Run Tests

```bash
pytest tests/
```

### Run with Coverage

```bash
pytest --cov=ansible_aap_syncpack tests/
```

### Test Configuration

Create `tests/test_config.json`:
```json
{
  "gateway_url": "https://test-gateway.example.com",
  "aap_username": "test-user",
  "aap_password": "test-password",
  "template_id": "1",
  "inventory_id": "1"
}
```

## Building Distribution

### Build Wheel Package

```bash
python setup.py bdist_wheel
```

Output: `dist/ansible_aap_syncpack-2.0.0-py3-none-any.whl`

### Install Built Package

```bash
pip install dist/ansible_aap_syncpack-2.0.0-py3-none-any.whl
```

## Troubleshooting

### Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Verify Token

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  https://gateway.aap.example.com/api/controller/v2/me/
```

### Check Gateway Connectivity

```bash
curl -k -u admin:password -X POST \
  https://gateway.aap.example.com/api/gateway/v1/tokens/ \
  -H "Content-Type: application/json" \
  -d '{"description":"Test Token","scope":"write"}'
```

### Common Issues

1. **Import Errors:** Ensure all dependencies are installed
2. **Connection Timeouts:** Check firewall rules and network connectivity
3. **Token Expiry:** Tokens expire after 365 days by default
4. **Gateway 502 Errors:** Check AAP controller service status

## Support

- **Documentation:** https://docs.sciencelogic.com
- **Support Portal:** https://support.sciencelogic.com
- **Email:** support@sciencelogic.com

## License

Proprietary - ScienceLogic, Inc.

## Changelog

### Version 2.0.0 (2024)

- Complete rewrite for AAP 2.7+ compatibility
- OAuth2 authentication implementation
- Platform Gateway routing support
- Automatic token management
- Enhanced error handling and retry logic
- Renamed modules for AAP terminology
- Updated API endpoint structure
- Added comprehensive migration documentation

### Version 1.0.1 (2023)

- Initial release for Ansible Tower
- Basic authentication support
- Direct API access to Tower endpoints
- Legacy module names (AnsibleTowerProvision)

## Credits

Developed by ScienceLogic, Inc.  
Copyright © 2024 ScienceLogic, Inc. All rights reserved.
