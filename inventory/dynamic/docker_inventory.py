#!/usr/bin/env python3
"""
Dynamic inventory script for Docker containers.

Usage:
    ansible-playbook -i inventory/dynamic/docker_inventory.py playbooks/site.yml
"""

import json
import subprocess
import sys


def get_containers():
    """Get running Docker containers with ansible-lab network."""
    result = subprocess.run(
        [
            "docker", "ps",
            "--filter", "network=ansible-lab",
            "--format", "{{.Names}}",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return [name for name in result.stdout.strip().split("\n") if name]


def build_inventory():
    containers = get_containers()

    inventory = {
        "all": {
            "children": {
                "web": {"hosts": {}},
                "db": {"hosts": {}},
            },
            "vars": {
                "ansible_connection": "community.docker.docker",
                "ansible_user": "root",
                "ansible_python_interpreter": "/usr/bin/python3",
            },
        },
    }

    for container in containers:
        host_entry = {"ansible_host": container}
        if container.startswith("web-"):
            inventory["all"]["children"]["web"]["hosts"][container] = host_entry
        elif container.startswith("db-"):
            inventory["all"]["children"]["db"]["hosts"][container] = host_entry
        else:
            if "hosts" not in inventory["all"]:
                inventory["all"]["hosts"] = {}
            inventory["all"]["hosts"][container] = host_entry

    return inventory


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--list":
        print(json.dumps(build_inventory(), indent=2))
    elif len(sys.argv) == 3 and sys.argv[1] == "--host":
        print(json.dumps({}))
    else:
        print("Usage: {} --list | --host <hostname>".format(sys.argv[0]))
        sys.exit(1)


if __name__ == "__main__":
    main()
