
# links
# openai/gpt-oss-20b = https://huggingface.co/openai/gpt-oss-20b
# openai/gpt-oss-120b = https://huggingface.co/openai/gpt-oss-120b
# deepseek-ai/DeepSeek-R1 = https://huggingface.co/deepseek-ai/DeepSeek-R1
# deepseek-ai/DeepSeek-V3 = https://huggingface.co/deepseek-ai/DeepSeek-V3
# Qwen/Qwen3-Coder-30B-A3B-Instruct = https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct
# Qwen/Qwen2.5-Coder-32B-Instruct = https://huggingface.co/Qwen/Qwen2.5-Coder-32B-Instruct
# Qwen/Qwen3-Coder-480B-A35B-Instruct = https://huggingface.co/Qwen/Qwen3-Coder-480B-A35B-Instruct
# meta-llama/Meta-Llama-3-8B-Instruct = https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct
# meta-llama/Llama-3.1-8B-Instruct = https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct
# meta-llama/Llama-4-Scout-17B-16E-Instruct = https://huggingface.co/meta-llama/Llama-4-Scout-17B-16E-Instruct
# meta-llama/Meta-Llama-3-70B-Instruct = https://huggingface.co/meta-llama/Meta-Llama-3-70B-Instruct
# Inference Providers = https://huggingface.co/inference/models


MODELS = [
    'openai/gpt-oss-20b', 'openai/gpt-oss-120b', 
    'deepseek-ai/DeepSeek-R1', 'deepseek-ai/DeepSeek-V3', 
    'Qwen/Qwen3-Coder-30B-A3B-Instruct', 'Qwen/Qwen2.5-Coder-32B-Instruct', 'Qwen/Qwen3-Coder-480B-A35B-Instruct',
    'meta-llama/Meta-Llama-3-8B-Instruct', 'meta-llama/Llama-3.1-8B-Instruct', 'meta-llama/Llama-4-Scout-17B-16E-Instruct', 'meta-llama/Meta-Llama-3-70B-Instruct'
]


ICONS = {
    'user' : ':material/person:', 
    'assistant' : ':material/robot_2:', 
    'Clear': ':material/delete:',
    'AI' : ':material/network_intel_node:',
    'Add' : ':material/add:'
}


PROVIDERS = [
    "black-forest-labs", "cerebras", "clarifai", "cohere", "fal-ai", "featherless-ai", "fireworks-ai", "groq", "hf-inference", "hyperbolic", "nebius", "novita", "nscale", "openai", "ovhcloud", "publicai", "replicate", "sambanova", "scaleway", "together", "wavespeed", "zai-org", 'auto'
]


PROVIDER_TYPES = [':cheapest', ':fastest']


GREETING_PHRASES = [
    "Hello! How can I help you today?",
    "Hi! How can I be of help?",
    "Welcome! Do you need help with anything?",
    "Hi! I'm here to help. What's your question?",
    "Hello! If you'd like, tell me what's the issue and I'll help."
]

TIMEOUT = 60