# Part 20: Ansible & Configuration Management

## Why We Need It
- Managing server packages, configuration files, and services manually across multiple machines causes drift, human error, and inconsistent environments.
- Ansible automates configuration using declarative YAML playbooks so target nodes reach and stay in a desired state.

## How It Works
- **Control Node:** Runs `ansible` or `ansible-playbook` commands.
- **Inventory:** Lists target hosts and groups (`inventory.ini` or YAML).
- **Agentless Execution:** Connects over SSH (or local/other transports) without requiring a heavy daemon on target nodes.
- **Modules & Idempotency:** Built-in modules (such as `ansible.builtin.file` and `ansible.builtin.copy`) check current state before making changes, so running the same playbook twice does not duplicate work unnecessarily.

## Common Interview Questions
1. **What is idempotency in Ansible?** Running the same task or playbook multiple times produces the same target state without unintended side effects or repeated changes once already satisfied.
2. **How does Ansible differ from Terraform?** Terraform focuses on provisioning and lifecycle management of infrastructure resources and tracks state in a state file; Ansible focuses on configuring software, files, and services inside machines.
3. **What is an Ansible inventory?** The list of managed hosts and logical groups that Ansible targets during playbook execution.
