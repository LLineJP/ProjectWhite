def get_tools_dict():
    tools = [
        {
            "type": "function",
            "function": {
                "name": "run_pwsh",
                "description": "run a command in Windows PowerShell 7.7.1 and return stdout, stderr and exit code.",
                "parameters": {
                    "type": "object",
                    "properties": {"command": {"type": "string"}},
                    "required": ["command"],
                },
            },
        }
    ]
    return tools
