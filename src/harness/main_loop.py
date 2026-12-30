from typing import Any

from ollama import chat

from ..utils.utils import connection_check
from .tools.pwsh import run_pwsh
from .tools.tool_manager import get_tools_dict


def use_tool(tool_calls, history):
    for tool_call in tool_calls:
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


def agent_loop(llm_model, history, keep_alive, on_chunk):
    ollama_url = "http://localhost:11434/"
    loop_count = 0

    tools = get_tools_dict()

    start = len(history)

    while loop_count <= 5:
        content: str = ""
        tool_calls = []

        # 疎通確認
        is_connected, reason = connection_check(ollama_url)
        if not is_connected:
            raise RuntimeError(reason)

        # 通信
        for chunk in chat(
            model=llm_model,
            messages=history,
            tools=tools,
            think=False,
            stream=True,
            keep_alive=keep_alive,
            options={"num_ctx": 8192},
        ):
            if chunk.message.content:
                content += chunk.message.content
                on_chunk(chunk.message.content)

            if chunk.message.tool_calls:
                tool_calls += chunk.message.tool_calls

        message: dict[str, Any] = {"role": "assistant", "content": content}
        if tool_calls:
            message["tool_calls"] = tool_calls
        history.append(message)

        if not tool_calls:
            return history[start:]

        calls_info = ", ".join(
            f"{tc.function.name}({tc.function.arguments})" for tc in tool_calls
        )
        on_chunk(f"\nRunning: {calls_info}\n")

        use_tool(tool_calls, history)
        loop_count += 1

    raise RuntimeError("over 5 times loop")
