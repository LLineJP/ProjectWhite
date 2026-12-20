from ollama import chat

from .pwsh import run
from .utils import connection_check


def agent_loop(llm_model, history):
    tools = [
        {
            "type": "function",
            "function": {
                "name": "run",
                "description": "Run a command in Windows PowerShell 7.7.1 and return stdout, stderr and exit code.",
                "parameters": {
                    "type": "object",
                    "properties": {"command": {"type": "string"}},
                    "required": ["command"],
                },
            },
        }
    ]

    ollama_url = "http://localhost:11434/"
    loop_count = 0

    is_connected, reason = connection_check(ollama_url)

    if is_connected:
        response = chat(
            model=llm_model,
            messages=history,
            tools=tools,
            think=False,
            stream=False,
            keep_alive="1m",
            options={"num_ctx": 8192},
        )
    else:
        return reason

    while True:
        if loop_count > 5:
            return "error: over 5 times loop"

        if not response.message.tool_calls:
            history.append(response.message)
            return history

        history.append(response.message)

        for tool_call in response.message.tool_calls:
            if tool_call.function.name == "run":
                command = tool_call.function.arguments["command"]
                output = run(command)

                history.append(
                    {
                        "role": "tool",
                        "tool_name": "run",
                        "content": str(output),
                    }
                )

            else:
                history.append(
                    {
                        "role": "tool",
                        "tool_name": tool_call.function.name,
                        "content": "error: unknown tool",
                    }
                )

        is_connected, reason = connection_check(ollama_url)

        if is_connected:
            response = chat(
                model=llm_model,
                messages=history,
                tools=tools,
                think=False,
                stream=False,
                keep_alive="1m",
                options={"num_ctx": 8192},
            )
        else:
            return reason

        loop_count += 1
