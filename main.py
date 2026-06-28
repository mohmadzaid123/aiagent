import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from call_function import available_functions, call_function

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("Missing GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser()
parser.add_argument("user_prompt", type=str)
parser.add_argument("--verbose", action="store_true")

args = parser.parse_args()

# =========================
# INIT CONVERSATION
# =========================
messages = [
    types.Content(
        role="user",
        parts=[types.Part(text=args.user_prompt)]
    )
]

# =========================
# AGENT LOOP
# =========================
for _ in range(3):

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[available_functions],
            temperature=0
        )
    )

    # safety check
    if response.usage_metadata is None:
        raise RuntimeError("No usage metadata")

    # verbose metadata
    if args.verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    # =========================
    # 1) ADD MODEL RESPONSE
    # =========================
    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    # =========================
    # 2) HANDLE FUNCTION CALLS
    # =========================
    if response.function_calls:
        function_responses = []

        for function_call in response.function_calls:
            result = call_function(function_call, verbose=args.verbose)

            # extract tool response
            fr = result.parts[0].function_response

            function_responses.append(
                types.Part.from_function_response(
                    name=fr.name,
                    response=fr.response
                )
            )

        # send tool results back to model
        messages.append(
            types.Content(
                role="user",
                parts=function_responses
            )
        )

        continue

    # =========================
    # FINAL RESPONSE (NO TOOLS)
    # =========================
    print(response.text)
    break

else:
    print("Error: Max iterations reached without final response")
