
import requests
import json
import time
MODEL = "qwen2.5:0.5b"
URL = "http://localhost:11434/api/chat"
requests_data = []
while True:
    prompt = input("\nEnter your prompt (exit to stop): ")
    if prompt.lower() == "exit":
        break
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False
    }
    start = time.perf_counter()
    response = requests.post(URL, json=payload)
    response.raise_for_status()
    data = response.json()
    latency = time.perf_counter() - start
    print("\nAI Response:")
    print(data["message"]["content"])
    input_tokens = data["prompt_eval_count"]
    output_tokens = data["eval_count"]
    generation_time = data["eval_duration"] / 1_000_000_000
    tps = output_tokens / generation_time if generation_time > 0 else 0
    request = {
        "id": len(requests_data) + 1,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency": latency,
        "generation_seconds": generation_time
    }
    requests_data.append(request)
    with open("ollama_requests.json", "w") as file:
        json.dump(requests_data, file, indent=4)
    print("\nRequest metrics:")
    print(request)
if requests_data:
    total_input = 0
    total_output = 0
    total_latency = 0
    total_generation_time = 0
    slowest_request = requests_data[0]
    for request in requests_data:
        total_input += request["input_tokens"]
        total_output += request["output_tokens"]
        total_latency += request["latency"]
        total_generation_time += request["generation_seconds"]
        if request["latency"] > slowest_request["latency"]:
            slowest_request = request
    average_latency = total_latency / len(requests_data)
    average_tps = (
        total_output / total_generation_time
        if total_generation_time > 0 else 0
    )
    print("\n  INFERENCE REPORT ")

    print("Total requests:", len(requests_data))
    print("Total input tokens:", total_input)
    print("Total output tokens:", total_output)

    print("Average latency:", round(average_latency, 2), "seconds")

    print("Slowest request:", slowest_request["id"])

    print("Generation speed:", round(average_tps, 2), "tokens/sec")
else:
    print("No requests recorded.")
