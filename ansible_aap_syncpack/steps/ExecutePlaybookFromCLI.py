"""
Execute Playbook From CLI Step

Executes Ansible playbooks directly via SSH CLI.
Useful for environments where direct controller API access is limited.
"""

from base_steps_syncpack.steps.QueryREST import QueryREST
from ipaascore import parameter_types
import paramiko
from io import StringIO
from ansible_aap_syncpack.util.common_parameters import (
    ssh_host,
    ssh_username,
    ssh_password,
    ssh_pem,
    ssh_pem_status,
    playbook,
)


class ExecutePlaybookFromCLI(QueryREST):
    """Execute Ansible playbook via SSH CLI"""
    
    def __init__(self):
        super(ExecutePlaybookFromCLI, self).__init__()
        self.friendly_name = "Call Ansible Playbook From CLI"
        self.description = "Execute Ansible playbook directly via SSH CLI"
        self.version = "2.0.0"
        
        # Remove QueryREST parameters we don't need
        del self.parameters["payload"]
        self.new_step_parameter(
            name="payload", 
            param_type=parameter_types.StringParameterLong(),
        )
        del self.parameters["relative_url"]
        self.new_step_parameter(
            name="relative_url", 
            param_type=parameter_types.StringParameterLong(),
        )
        
        # Add SSH parameters
        self.add_step_parameter_from_object(ssh_host)
        self.add_step_parameter_from_object(ssh_username)
        self.add_step_parameter_from_object(ssh_password)
        self.add_step_parameter_from_object(ssh_pem)
        self.add_step_parameter_from_object(ssh_pem_status)
        self.add_step_parameter_from_object(playbook)
        
        self.new_step_parameter(
            name="extra_vars",
            description="Extra variables to pass to playbook (JSON format)",
            required=False,
            default_value="",
            param_type=parameter_types.StringParameterLong(),
        )

    def execute(self):
        """Execute playbook via SSH CLI using paramiko"""
        ssh_host_val = self.get_parameter("ssh_host")
        username = self.get_parameter("ssh_username")
        password = self.get_parameter("ssh_password")
        pem_key = self.get_parameter("ssh_pem")
        use_pem = self.get_parameter("ssh_pem_status") == "enabled"
        playbook_name = self.get_parameter("playbook")
        extra_vars = self.get_parameter("extra_vars")
        
        if not ssh_host_val or not username or not playbook_name:
            raise ValueError("ssh_host, ssh_username, and playbook are required")
        
        if not use_pem and not password:
            raise ValueError("Either ssh_password or ssh_pem must be provided")
        
        self.logger.info(f"Executing playbook '{playbook_name}' on {ssh_host_val}")
        
        # Build ansible-playbook command
        cmd = f"ansible-playbook {playbook_name}"
        
        if extra_vars and extra_vars.strip():
            cmd += f" --extra-vars '{extra_vars}'"
        
        self.logger.info(f"Command: {cmd}")
        
        # Connect via SSH and execute
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            if use_pem:
                # Use PEM key authentication
                private_key_file = StringIO()
                private_key_file.write(pem_key)
                private_key_file.seek(0)
                ki = paramiko.RSAKey.from_private_key(private_key_file)
                ssh.connect(ssh_host_val, username=username, pkey=ki)
            else:
                # Use password authentication
                ssh.connect(ssh_host_val, username=username, password=password)
            
            # Execute command
            stdin, stdout, stderr = ssh.exec_command(cmd)
            
            stdout_lines = stdout.readlines()
            stderr_lines = stderr.readlines()
            
            if not stdout_lines:
                stdout_lines = []
            if not stderr_lines:
                stderr_lines = []
            
            result = {
                "stdout": stdout_lines,
                "stderr": stderr_lines,
                "playbook": playbook_name,
                "host": ssh_host_val,
            }
            
            self.logger.info(f"Playbook execution result: {result}")
            self.save_data_for_next_step(result)
            self.logger.info(f"Playbook '{playbook_name}' executed successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to execute playbook: {str(e)}")
            raise
        finally:
            ssh.close()
