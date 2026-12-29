from ollama import chat

from ..controllers.tool_manager import get_tools_dict
from ..tools.pwsh import run_pwsh
from .utils import connection_check


def use_tool(response, history):
    for tool_call in response.message.tool_calls:
        if tool_call.function.name == "run_pwsh":
            command = tool_call.function.arguments["command"]
            output = run_pwsh(command)

            history.append(
                {
                    "role": "tool",
                    "tool_name": "run_pwsh",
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


def agent_loop(llm_model, history):

    ollama_url = "http://localhost:11434/"
    loop_count = 0

    is_connected, reason = connection_check(ollama_url)

    tools = get_tools_dict()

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

        use_tool(response, history)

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
