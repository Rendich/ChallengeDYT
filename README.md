# 🧠 Ollama + LangChain + Gradio Demo

An AI application built with **Python**, **LangChain**, **Ollama** and **Gradio** to explore large/local language models and interactive chat interfaces.

It creates an agent that can do a PDF proposal based on an itinerary (csv format with fixed columns). The input for the agent is an itinerary, the output a PDF file that is inserted on a Google bucket. 
The PDF proposal includes at least 3 images from another Google bucket.

**NOTE**: It is a concept proof of [Ollama and OpenAI compatibility](https://ollama.com/blog/openai-compatibility) and [Ollama+langchain tools (Ollama tool calling uses the OpenAI compatible web server specification)](https://docs.langchain.com/oss/python/integrations/chat/ollama#tool-calling).

---

## 🚀 Built With
- **Python 3.12**
- **LangChain** – modular LLM orchestration
- **Ollama** – local LLM runtime
- **Gradio** – user-friendly web interface

---

## ⚙️ Getting Started

### 1️⃣ Prerequisites

#### 🧩 Install Ollama
Download and install Ollama:  
👉 [https://ollama.com/download](https://ollama.com/download)

Then download the model:

```bash
ollama run qwen2.5:1.5b
# or
ollama pull qwen2.5:1.5b
```
Current model reference:
🔗 https://ollama.com/library/qwen2.5:1.5b

# 2️⃣ Installation
Create and/or activate a virtual environment (recommended):
```bash
conda create -n ollama_langchain python=3.12 -y
conda activate ollama_langchain
pip install -r requirements.txt
```


# 🧠 Notes
Make sure Ollama is running before executing the app.
You can switch models by replacing the model name in the code (qwen2.5:1.5b).

# ▶️ Usage
Run the app locally:
```bash
python app.py
```
Then open the Gradio interface (the terminal will display a local URL, e.g. http://127.0.0.1:7860).

# 📂 Project Structure
```bash
.
├── app.py                   # Main application entry point
├── config.py                # Global configuration and environment settings
├── data                     # Input and output data folder
│   ├── input.csv            # Input dataset
│   ├── salida.html          # Auto-generated HTML output
│   └── propuesta.pdf        # Auto-generated PDF output. Example from UI: "propuesta 2025-11-17 20_34_27.pdf"
├── README.md                # Project documentation
├── requirements.txt         # Python dependencies
├── templates                # HTML templates for rendering
│   └── demo.html            # Base HTML template
├── tools                    # Modular tools for specific tasks
│   ├── __init__.py
│   ├── agent_writer.py      # AI writing/generation tool
│   ├── copy_tools.py        # Utilities for text/copy manipulation
│   ├── csv_to_json.py       # CSV → JSON parsing utilities
│   ├── html_tools.py        # HTML creation/manipulation tools
│   ├── image_tools.py       # Image processing utilities
│   └── pdf_tools.py         # PDF generation tools
└── utils
    ├── __init__.py
    ├── logger.py            # Centralized logging configuration
    └── utils.py             # General-purpose helper functions

```


## 📝 TODO

The following improvements are planned to enhance performance, scalability, and flexibility of the application:

### 🔹 Parallel Image Downloading
- Implement asynchronous or multithreaded image downloads to reduce processing time.  
- Evaluate `asyncio`, `aiohttp`, or a thread-based approach depending on I/O constraints.  
- Add retry logic and caching to improve reliability for large batches of images.

### 🔹 Parallel Text Generation
- Enable concurrent text generation tasks using:
  - `asyncio` (recommended for API-bound workloads)
  - multiprocessing (for CPU-bound local models)
- Implement rate-limit–aware batching when using external APIs.

### 🔹 Support for More Powerful Models
- Allow configurable selection of larger or more capable language models depending on the use case.  
- Add a model registry so developers can switch between:
  - lightweight/local models for speed  
  - advanced models (e.g., GPT-5 series, Claude, Gemini, Llama 3+) for higher quality output

### 🔹 Optional Integration with OpenAI or Other Providers
- Add a flexible provider abstraction layer to support multiple LLM backends:
  - OpenAI API  
  - Anthropic  
  - Google Gemini  
  - Local models via Ollama or Hugging Face  
- Ensure the application can fall back to alternative providers when quotas are reached or APIs are unavailable.
- Externalize all credentials and provider settings through `config.py` or environment variables.


# 📬 Contact
Author: Ricardo Rendich
📧 https://github.com/Rendich  
🧩 Contributions, feedback, and suggestions are welcome!
