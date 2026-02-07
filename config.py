"""Configuration"""
import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your-api-key-here")
MODEL = "gpt-4o"
TEMPERATURE = 0.7

# Output Configuration
MAX_STORY_LENGTH = 4000
OUTPUT_DIR = "outputs"

# System Configuration
ENABLE_VALIDATION = True
VERBOSE = True

# Parallelism
MAX_PARALLEL_REQUESTS = int(os.getenv("MAX_PARALLEL_REQUESTS", "4"))

# Quality settings
SCENE_GENERATION_TEMPERATURE = 0.85
DNA_EXTRACTION_TEMPERATURE = 0.3

# Retry configuration
MAX_API_RETRIES = int(os.getenv("MAX_API_RETRIES", "3"))
BASE_RETRY_DELAY = float(os.getenv("BASE_RETRY_DELAY", "2.0"))
