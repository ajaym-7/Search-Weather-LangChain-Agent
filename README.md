# LangChain AI Agent

A ReAct-style AI agent built with LangChain, powered by Google Gemini and Tavily web search, with a Streamlit chat interface.

![AI Agent UI](assets/screenshot.png)

## Features

- Chat interface built with Streamlit (light and dark theme support)
- Live web search via Tavily
- Live progress display while the agent works
- ReAct agent loop using LangChain

## Prerequisites

- [Conda](https://docs.conda.io/en/latest/miniconda.html) (or Python 3.11/3.12 with `venv`)
- API keys for:
  - [Google Gemini](https://aistudio.google.com/apikey) (Or any other works too)
  - [Tavily](https://tavily.com/)
  - [Weatherstack](https://weatherstack.com/)

## Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/ajaym-7/Search-Weather-LangChain-Agent.git
   cd Search-Weather-LangChain-Agent
   ```

2. **Create and activate an environment**

   ```bash
   conda create -n langagent python=3.12 -y
   conda activate langagent
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your API keys**

   Copy the example file and fill in your own keys:

   ```bash
   cp .env.example .env        # Windows: copy .env.example .env
   ```

   Your `.env` should look like:

   ```
   GEMINI_API_KEY=your-gemini-key
   TAVILY_API_KEY=your-tavily-key
   WEATHERSTACK_API_KEY=your-weatherstack-key
   ```

5. **Run the app**

   ```bash
   streamlit run ui.py
   ```

   Then open http://localhost:8501 in your browser.

## Project Structure

```
├── app.py              # Agent, tools, and LLM setup
├── ui.py               # Streamlit chat interface
├── requirements.txt    # Python dependencies
├── research/           # Experiments and demo notebook
└── assets/             # README images
```

## Notes

Never commit your `.env` file. It is listed in `.gitignore`.