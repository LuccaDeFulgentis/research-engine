import os
from ollama import Client

MODEL_NAME = "qwen3:4b"

# Initialize Ollama client
client = Client(
    host=os.getenv("OLLAMA_HOST", "http://localhost:11434")
)


# Generate an LLM response
def generate_response(prompt: str, system_prompt: str = "", schema=None):
    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        format=schema.model_json_schema() if schema else None,
        think=True,
        options={
            "temperature": 0.1,
            "num_ctx": 8192
        }
    )

    content = response.message.content

    # Validate structured output
    if schema:
        return schema.model_validate_json(content)

    return content


if __name__ == "__main__":
    print(generate_response("Explain MRI in three sentences."))