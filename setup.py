from setuptools import setup, find_packages

setup(
    name="slack-bot-agent",
    version="1.0.0",
    description="AI Agent for Slack - Reads messages, extracts tasks, schedules calendar events",
    author="Ananya",
    python_requires=">=3.10",
    packages=find_packages(),
    install_requires=[
        "langchain>=0.3.0",
        "langgraph>=0.2.0",
        "langchain-groq>=0.2.0",
        "pydantic>=2.0.0",
        "python-dotenv>=1.0.0",
        "slack-sdk>=3.27.0",
        "google-api-python-client>=2.100.0",
        "google-auth-httplib2>=0.2.0",
        "google-auth-oauthlib>=1.2.0",
        "certifi>=2024.0.0",
        "httplib2>=0.22.0",
    ],
    entry_points={
        "console_scripts": [
            "slack-bot=scripts.run_agent:main",
        ],
    },
)
