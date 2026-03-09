"""CLI entry point for running the Slack Bot Agent."""

import os
import sys
import argparse
import logging
from uuid import uuid4
from langchain_core.messages import HumanMessage

# Add project root to path if running directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import settings
from src.agent.graph import build_agent


def setup_logging():
    """Configure basic console logging."""
    level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    # Silence noisy loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("slack_sdk").setLevel(logging.WARNING)
    logging.getLogger("googleapiclient").setLevel(logging.WARNING)


def main():
    parser = argparse.ArgumentParser(description="Run the Slack Bot AI Agent")
    parser.add_argument("--channel", type=str, default=settings.DEFAULT_CHANNEL,
                        help="Slack channel to monitor")
    parser.add_argument("--prompt", type=str, 
                        help="Custom instructions for the agent")
    parser.add_argument("--hitl", action="store_true",
                        help="Enable Human-In-The-Loop (pause before tools)")
    args = parser.parse_args()

    setup_logging()
    
    # Validate environment
    errors = settings.validate()
    if errors:
        print("Configuration errors found:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        print("Please check your .env file.", file=sys.stderr)
        sys.exit(1)
        
    print("🤖 Starting Slack Bot Agent...")
    print(f"📡 Target Channel: #{args.channel}")
    print(f"🧠 Model: {settings.LLM_MODEL}")
    print("-" * 50)
    
    try:
        app = build_agent(human_in_the_loop=args.hitl)
        
        # Thread ID enables conversation memory
        thread_id = str(uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        
        default_prompt = f"Please read the #{args.channel} slack channel, categorize all messages into tasks, schedule calendar events for items that need a specific time, and add everything else to my to-do list."
        user_input = args.prompt or default_prompt
        
        print(f"User: {user_input}\n")
        
        # Run the agent in streaming mode
        for step in app.stream({"messages": [HumanMessage(content=user_input)]}, config=config, stream_mode="updates"):
            for node_name, update in step.items():
                messages = update.get("messages", [])
                for msg in messages:
                    if hasattr(msg, "tool_calls") and msg.tool_calls:
                        if args.hitl:
                            print(f"\n[PAUSED] Agent wants to run tools:")
                            for tc in msg.tool_calls:
                                print(f"  - {tc['name']}({tc['args']})")
                            
                            choice = input("\nApprove execution? (y/n): ").strip().lower()
                            if choice == 'y':
                                print("Approved. Resuming...")
                                # Resume execution
                                list(app.stream(None, config=config, stream_mode="updates"))
                            else:
                                print("Execution rejected by user.")
                                sys.exit(0)
                    elif msg.content:
                        print(f"\n[Agent]:\n{msg.content}\n")
                        
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
