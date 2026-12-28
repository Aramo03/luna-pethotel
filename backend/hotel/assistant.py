import json
import logging
import os

from openai import APIConnectionError, APIError, APIStatusError, APITimeoutError, OpenAI, RateLimitError


REQUIRED_MODEL = "gpt-6-luna"
logger = logging.getLogger(__name__)


class AssistantUnavailable(Exception):
    pass


class AssistantProviderError(Exception):
    pass


def validate_configuration():
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise AssistantUnavailable("OPENAI_API_KEY is not configured.")
    model = os.environ.get("OPENAI_MODEL", REQUIRED_MODEL).strip()
    if model != REQUIRED_MODEL:
        raise AssistantUnavailable(f"OPENAI_MODEL must be exactly {REQUIRED_MODEL}.")


def responses_stream(messages, tools, execute_tool, max_tool_calls=4):
    validate_configuration()
    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"].strip(),
        timeout=25.0,
        max_retries=0,
    )
    model = os.environ.get("OPENAI_MODEL", REQUIRED_MODEL).strip()
    instructions = messages[0]["content"]
    input_items = list(messages[1:])
    calls_used = 0

    try:
        while True:
            response = None
            completed = False
            stream = client.responses.create(
                model=model,
                instructions=instructions,
                input=input_items,
                tools=tools,
                store=False,
                max_output_tokens=700,
                stream=True,
            )
            for event in stream:
                if event.type == "response.output_text.delta":
                    if event.delta:
                        yield event.delta
                elif event.type == "response.completed":
                    response = event.response
                    completed = True
                elif event.type in {"response.failed", "response.incomplete", "error"}:
                    raise AssistantProviderError("OpenAI did not complete the response.")

            if not completed or response is None:
                raise AssistantProviderError("OpenAI stream ended before response.completed.")

            function_calls = [item for item in response.output if item.type == "function_call"]
            if not function_calls:
                return

            input_items.extend(item.model_dump(mode="json", exclude_none=True) for item in response.output)
            for call in function_calls:
                calls_used += 1
                if calls_used > max_tool_calls:
                    raise AssistantProviderError("The assistant reached its safe tool-call limit.")
                try:
                    arguments = json.loads(call.arguments)
                    output = execute_tool(call.name, arguments)
                except (ValueError, TypeError, KeyError, json.JSONDecodeError):
                    output = {"error": "The requested business lookup could not be completed."}
                input_items.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": json.dumps(output, ensure_ascii=False),
                })
    except AssistantProviderError:
        raise
    except APIStatusError as error:
        logger.error(
            "OpenAI Responses API error: status=%s code=%s request_id=%s detail=%s",
            error.status_code,
            getattr(error, "code", None),
            getattr(error, "request_id", None),
            str(error)[:300],
        )
        raise AssistantProviderError("The OpenAI Responses API request failed.") from error
    except (APITimeoutError, APIConnectionError, RateLimitError, APIError, TimeoutError, OSError) as error:
        logger.error("OpenAI Responses API transport error: %s", type(error).__name__)
        raise AssistantProviderError("The OpenAI Responses API request failed.") from error
