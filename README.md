# CrewAI News Reader

A multi-agent news research and summarization system built with **CrewAI**, **Llama 3.2**, **Ollama**, **Serper**, **Playwright**, and **uv**.

The application accepts a news topic, searches for recent articles, extracts content from credible sources, creates structured summaries, and produces a publication-ready Markdown news briefing.

The language model runs locally through Ollama, so the project does not require an OpenAI API key.

---

## Overview

Searching for news manually can be time-consuming. Search results often contain duplicate stories, outdated articles, topic pages, low-quality sources, and incomplete information.

This project uses a team of specialized AI agents to automate the workflow:

1. Search for recent news articles about a user-provided topic.
2. Identify credible and relevant sources.
3. Scrape the content of individual articles.
4. Filter failed, outdated, duplicate, or low-quality results.
5. Generate multiple levels of summaries.
6. Organize the findings into a final editorial-style briefing.

Each agent has a specific responsibility and passes its results to the next agent.

---

## Key Features

- Multi-agent workflow powered by CrewAI
- Local Llama 3.2 model through Ollama
- No OpenAI API key required
- Live news search using Serper
- Article scraping using Playwright
- HTML parsing and cleaning using BeautifulSoup
- Source, publication date, and URL preservation
- Duplicate and low-quality content filtering
- Credibility and relevance scoring
- Multi-level article summaries
- Publication-ready Markdown reports
- Dependency management using `uv`
- User-defined news topics through the terminal

---

## Agent Architecture

### 1. News Hunter Agent

The News Hunter Agent searches for recent articles related to the requested topic.

Responsibilities:

- Create focused search queries
- Find recent and relevant news articles
- Select individual article pages
- Reject homepages, category pages, topic hubs, and tag pages
- Scrape article content
- Extract article metadata
- Remove duplicate stories
- Assign credibility and relevance scores
- Preserve exact article URLs

### 2. Summarizer Agent

The Summarizer Agent receives the verified articles collected by the News Hunter Agent.

For each article, it creates:

- A headline summary of no more than 280 characters
- A concise executive summary
- A detailed contextual summary
- A list of supported facts
- A section describing uncertainty or limitations

The agent is instructed to use only the evidence collected during the article-harvesting stage.

### 3. Curator Agent

The Curator Agent acts as the final news editor.

Responsibilities:

- Select the most significant lead story
- Group related developments
- Remove repeated information
- Organize the report into readable sections
- Explain why major developments matter
- Separate confirmed reporting from analysis
- Preserve article links and source attribution
- Produce the final publication-ready briefing

---

## Workflow

```text
User enters a news topic
          |
          v
   Serper web search
          |
          v
   News Hunter Agent
   - Searches for articles
   - Scrapes article content
   - Filters invalid results
          |
          v
   Summarizer Agent
   - Produces article summaries
   - Extracts supported facts
          |
          v
   Curator Agent
   - Prioritizes stories
   - Creates the final briefing
          |
          v
   Markdown reports are saved
   in the output directory
```

---

## Technology Stack

| Technology | Purpose |
|---|---|
| CrewAI | Multi-agent orchestration |
| Llama 3.2 | Local language model |
| Ollama | Runs Llama 3.2 locally |
| uv | Python project and dependency management |
| Serper | Live web and news search |
| Playwright | Browser-based article scraping |
| BeautifulSoup | HTML parsing and text extraction |
| python-dotenv | Environment-variable management |
| YAML | Agent and task configuration |
| Markdown | Generated news reports |

---

## Project Structure

```text
news-reader-crewai/
├── main.py
├── tools.py
├── pyproject.toml
├── uv.lock
├── .env
├── .gitignore
├── README.md
├── config/
│   ├── agents.yaml
│   └── tasks.yaml
└── output/
    ├── content_harvest.md
    ├── summary.md
    └── final_report.md
```

### File Descriptions

#### `main.py`

Defines:

- The local Llama 3.2 model
- CrewAI agents
- CrewAI tasks
- Task dependencies
- Sequential execution
- User topic input
- Final output handling

#### `tools.py`

Contains:

- The Serper search tool
- The custom Playwright article scraper
- Article metadata extraction
- HTML cleaning functions
- Article validation logic

#### `config/agents.yaml`

Defines each agent's role, goal, backstory, behavior, and date-awareness settings.

#### `config/tasks.yaml`

Defines the instructions and expected outputs for article harvesting, article summarization, and final report assembly.

#### `output/`

Stores the generated Markdown reports.

---

## Requirements

Before running the project, install:

- Python 3.10 or newer
- `uv`
- Ollama
- Git
- A Serper API key

This project does not require an OpenAI API key.

Ollama runs Llama 3.2 locally. Serper is used only to retrieve current search results from the internet.

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/news-reader-crewai.git
cd news-reader-crewai
```

Replace the repository URL with your own GitHub repository URL.

### 2. Install `uv`

On macOS or Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Restart your terminal after installation.

Verify that `uv` is installed:

```bash
uv --version
```

On macOS, you can also install `uv` with Homebrew:

```bash
brew install uv
```

### 3. Install Project Dependencies

If the repository already contains `pyproject.toml` and `uv.lock`, run:

```bash
uv sync
```

To add the required dependencies manually, run:

```bash
uv add "crewai[litellm]" crewai-tools python-dotenv playwright beautifulsoup4
```

The quotation marks around `"crewai[litellm]"` prevent shells such as `zsh` from interpreting the square brackets.

### 4. Install Playwright Chromium

```bash
uv run playwright install chromium
```

---

## Ollama and Llama 3.2 Setup

### 1. Install Ollama

On macOS:

```bash
brew install --cask ollama
```

Verify the installation:

```bash
ollama --version
```

### 2. Download Llama 3.2

```bash
ollama pull llama3.2
```

Confirm that the model is installed:

```bash
ollama list
```

You should see `llama3.2` in the model list.

### 3. Start Ollama

Open a terminal and run:

```bash
ollama serve
```

Keep this terminal open while running the CrewAI project.

If Ollama reports that port `11434` is already in use, Ollama is likely already running.

Test the model:

```bash
ollama run llama3.2 "Reply with exactly: Llama is working"
```

Test the local Ollama server:

```bash
curl http://localhost:11434/api/tags
```

---

## Environment Variables

The project uses Serper to retrieve live search results.

Create a `.env` file in the project root:

```bash
touch .env
```

Add your Serper API key:

```env
SERPER_API_KEY=your_actual_serper_api_key
```

Do not add spaces around the equals sign.

The project does not need an OpenAI key.

Add `.env` to `.gitignore`:

```bash
echo ".env" >> .gitignore
```

Recommended `.gitignore`:

```gitignore
.env
.venv/
__pycache__/
*.pyc
.DS_Store
output/
```

Remove `output/` from `.gitignore` when you want to publish example reports in the repository.

### Verify the Serper Key

```bash
uv run python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('SERPER_API_KEY loaded:', bool(os.getenv('SERPER_API_KEY')))"
```

Expected output:

```text
SERPER_API_KEY loaded: True
```

Never publish your real API key or commit the `.env` file to GitHub.

---

## Running the Project

The application requires two terminals.

### Terminal 1: Start Ollama

```bash
ollama serve
```

Keep this terminal running.

### Terminal 2: Run the News Reader

Navigate to the project directory:

```bash
cd "/path/to/news-reader-crewai"
```

Run the application:

```bash
uv run python main.py
```

The program will ask for a topic:

```text
Enter a news topic (press Enter for Cambodia-Thailand conflict):
```

Example topics:

```text
latest artificial intelligence news
```

```text
Cambodia-Thailand border conflict
```

```text
recent biotechnology developments
```

```text
Federal Reserve interest rate policy
```

```text
global semiconductor industry news
```

Pressing Enter without entering a topic uses the default topic defined in `main.py`.

---

## Generated Reports

### `output/content_harvest.md`

Contains:

- Search summary
- Accepted articles
- Publisher names
- Publication dates
- Exact URLs
- Categories
- Credibility scores
- Relevance scores
- Scraped article evidence

### `output/summary.md`

Contains:

- Headline summaries
- Executive summaries
- Detailed summaries
- Key supported facts
- Uncertainty and limitations

### `output/final_report.md`

Contains:

- Executive overview
- Lead story
- Additional developments
- Editorial analysis
- Key themes
- Why the developments matter
- Future developments to watch
- Full source list

---

## Llama 3.2 Configuration

The local model is configured in `main.py`:

```python
local_llm = LLM(
    model="ollama/llama3.2",
    base_url="http://localhost:11434",
    temperature=0.1,
)
```

The model is assigned directly to every agent:

```python
return Agent(
    config=self.agents_config["news_hunter_agent"],
    llm=self.local_llm,
    tools=[search_tool, scrape_tool],
    verbose=True,
)
```

Because the model is assigned in Python, `agents.yaml` does not need an OpenAI model entry.

---

## Sequential Task Execution

The crew uses a sequential process:

```python
return Crew(
    agents=self.agents,
    tasks=self.tasks,
    process=Process.sequential,
    verbose=True,
)
```

The summarization task receives the harvesting task output:

```python
@task
def summarization_task(self) -> Task:
    return Task(
        config=self.tasks_config["summarization_task"],
        context=[self.content_harvesting_task()],
    )
```

The final report task receives the summarization output:

```python
@task
def final_report_assembly_task(self) -> Task:
    return Task(
        config=self.tasks_config["final_report_assembly_task"],
        context=[self.summarization_task()],
    )
```

A task should never reference itself in its own `context`, because that causes recursive execution.

---

## Search and Scraping

### Serper Search Tool

```python
search_tool = SerperDevTool(
    n_results=8,
)
```

This retrieves live search results related to the requested topic.

### Custom Article Scraper

The custom Playwright scraper:

- Opens each article in a headless Chromium browser
- Waits for the page to load
- Extracts the page HTML
- Removes navigation, scripts, advertisements, and unrelated elements
- Extracts the article headline
- Extracts publication-date metadata
- Extracts publisher information
- Collects readable article paragraphs
- Rejects pages with insufficient article content
- Limits excessively long article text

Some websites may block automated browsers, require subscriptions, or use anti-bot protection. These pages are rejected instead of being treated as successfully verified sources.

---

## Reliability Controls

The project includes several safeguards:

- Agents are instructed not to invent URLs.
- Scraped pages must return a successful result.
- Failed pages are excluded.
- Downstream agents use only prior task outputs.
- Exact publication names and URLs are preserved.
- Uncertainty is separated from confirmed reporting.
- Duplicate stories are removed.
- The number of accepted articles is limited.
- A low model temperature encourages stable output.
- Unsupported claims, quotations, and statistics are prohibited.

These controls reduce hallucinations, but generated reports should still be reviewed before publication or decision-making.

---

## Why Use Llama 3.2 Locally?

Running Llama 3.2 through Ollama provides several benefits:

- No OpenAI API key is required.
- Model inference runs locally.
- There are no per-request OpenAI model charges.
- The developer controls the local model configuration.
- The system is convenient for experimentation and learning.
- The same local model can power all CrewAI agents.

The project still requires internet access for live news search because a local language model cannot independently retrieve current events.

---

## Why Use `uv`?

`uv` is used for Python dependency and environment management.

It provides:

- Fast package installation
- Automatic virtual-environment management
- Reproducible dependency locking
- Project configuration through `pyproject.toml`
- Dependency locking through `uv.lock`
- Simple execution inside the project environment

Common commands:

```bash
uv add package-name
```

```bash
uv sync
```

```bash
uv run python main.py
```

```bash
uv run playwright install chromium
```

---

## Troubleshooting

### CrewAI Requests an `OPENAI_API_KEY`

Confirm that every agent receives the local model:

```python
llm=self.local_llm
```

Confirm the Ollama configuration:

```python
local_llm = LLM(
    model="ollama/llama3.2",
    base_url="http://localhost:11434",
)
```

Remove any OpenAI model references from `agents.yaml`.

### Ollama Connection Error

Start Ollama:

```bash
ollama serve
```

Test the server:

```bash
curl http://localhost:11434/api/tags
```

Confirm that Llama 3.2 is installed:

```bash
ollama list
```

### `SERPER_API_KEY` Is Not Found

Confirm that `.env` is in the project root beside `main.py`.

```env
SERPER_API_KEY=your_actual_key
```

Verify the variable:

```bash
uv run python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(bool(os.getenv('SERPER_API_KEY')))"
```

Make sure `load_dotenv()` runs before `tools.py` is imported.

### Playwright Chromium Is Missing

```bash
uv run playwright install chromium
```

### An Article Fails to Scrape

Some publishers may:

- Block automated browsers
- Require a subscription
- Use anti-bot protection
- Restrict access by region
- Load article content through unsupported scripts

The agent should reject failed pages and continue with other sources.

### The Model Stops Before Completing the Report

Llama 3.2 is a relatively small local model. Possible solutions:

- Reduce the number of accepted articles.
- Shorten the article evidence.
- Reduce summary lengths.
- Process articles individually.
- Use a larger Ollama model.

---

## Limitations

- Search quality depends on Serper.
- Some publishers block automated scraping.
- Paywalled articles may not be accessible.
- Publication dates may be unavailable on some websites.
- Local models may make less reliable tool calls than larger hosted models.
- Credibility scores are generated judgments, not formal source audits.
- The project may not discover every relevant article.
- Live search requires an internet connection.
- Generated reports should be reviewed before publication.

---

## Future Improvements

- Scheduled daily news briefings
- RSS-feed ingestion
- Topic-specific trusted-source lists
- Semantic duplicate detection
- Persistent article storage
- Database integration
- Email delivery
- PDF report generation
- Web-based user interface
- Sentiment and bias analysis
- Multilingual news translation
- Automated fact comparison across publishers
- Citation validation
- Support for larger local Ollama models

---

## Responsible Use

This project is intended for learning, experimentation, research, and personal news aggregation.

Before publishing or acting on a generated report:

- Open and review the original article links.
- Confirm dates, quotations, and statistics.
- Review developing or disputed claims.
- Consider publisher bias and missing perspectives.
- Do not treat model-generated credibility scores as definitive.

The agents help organize information, but they do not replace professional fact-checking or editorial review.

---

## Author

**Gihyun Derek Kim**

Built as a practical exploration of:

- Multi-agent AI systems
- CrewAI orchestration
- Local large language models
- Web search and scraping
- News summarization
- Automated editorial workflows

---

## License

This project is available for educational and personal-development purposes.

Add a license before publicly distributing the project. The MIT License is a common option for open-source software projects.
