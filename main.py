import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()
api_key = os.environ.get("OPENROUTER_API_KEY")

if api_key == None:
    raise  RuntimeError('No key found')

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)

parser = argparse.ArgumentParser(description="Chatpot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": args.user_prompt},
]

for _ in range(20):
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages, # type: ignore
        temperature=0,
        tools=available_functions, # type: ignore
    ) 
    prompt_token = response.usage.prompt_tokens # type: ignore
    completion_tokens = response.usage.completion_tokens # type: ignore
    user_prompt = args.user_prompt

    if args.verbose:
        print("User prompt:", user_prompt)
        print("Prompt tokens:", prompt_token)
        print("Response tokens:", completion_tokens)


    message = response.choices[0].message
    messages.append(message)

    if not message.tool_calls:
        print(message.content)
        break
    else:
        for tool_call in message.tool_calls:
            result_message = call_function(tool_call, verbose=args.verbose)
            messages.append(result_message)
            if not result_message.get("content"):
                raise RuntimeError("Tool call returned empty content")
            if args.verbose:
                print(f"-> {result_message['content']}")


else:
    print("no final response exiting")
    sys.exit(1)