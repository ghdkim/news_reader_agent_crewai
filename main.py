import os

from dotenv import load_dotenv


# Load environment variables BEFORE importing tools.py.
# SerperDevTool is created when tools.py is imported.
load_dotenv()

if not os.getenv("SERPER_API_KEY"):
    raise ValueError(
        "SERPER_API_KEY was not found.\n"
        "Create a .env file in the project root and add:\n"
        "SERPER_API_KEY=your_actual_key"
    )


from crewai import Agent, Crew, LLM, Process, Task
from crewai.project import CrewBase, agent, crew, task

from tools import scrape_tool, search_tool


@CrewBase
class NewsReaderAgent:
    """News-reader crew powered by local Llama 3.2 through Ollama."""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    local_llm = LLM(
        model="ollama/llama3.2",
        base_url="http://localhost:11434",
        temperature=0.1,
    )

    @agent
    def news_hunter_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["news_hunter_agent"],
            llm=self.local_llm,
            function_calling_llm=self.local_llm,
            tools=[search_tool, scrape_tool],
            allow_delegation=False,
            max_iter=15,
            verbose=True,
        )

    @agent
    def summarizer_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["summarizer_agent"],
            llm=self.local_llm,
            allow_delegation=False,
            max_iter=10,
            verbose=True,
        )

    @agent
    def curator_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["curator_agent"],
            llm=self.local_llm,
            allow_delegation=False,
            max_iter=10,
            verbose=True,
        )

    @task
    def content_harvesting_task(self) -> Task:
        return Task(
            config=self.tasks_config["content_harvesting_task"],
        )

    @task
    def summarization_task(self) -> Task:
        return Task(
            config=self.tasks_config["summarization_task"],
            context=[self.content_harvesting_task()],
        )

    @task
    def final_report_assembly_task(self) -> Task:
        return Task(
            config=self.tasks_config["final_report_assembly_task"],
            context=[self.summarization_task()],
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
            memory=False,
            cache=True,
        )


def main() -> None:
    topic = input(
        "Enter a news topic "
        "(press Enter for Cambodia-Thailand conflict): "
    ).strip()

    if not topic:
        topic = "Cambodia-Thailand conflict"

    print(f"\nStarting news reader for: {topic}\n")

    try:
        result = NewsReaderAgent().crew().kickoff(
            inputs={
                "topic": topic,
            }
        )

    except Exception as exc:
        print("\nThe news-reader crew failed.")
        print(f"Error type: {type(exc).__name__}")
        print(f"Error message: {exc}")
        raise

    print("\n" + "=" * 70)
    print("FINAL NEWS REPORT")
    print("=" * 70)
    print(result.raw)

    print("\nGenerated files:")
    print("- output/content_harvest.md")
    print("- output/summary.md")
    print("- output/final_report.md")


if __name__ == "__main__":
    main()