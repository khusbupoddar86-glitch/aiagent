import json
import requests
import webbrowser
from datetime import datetime
from typing import Dict, List, Any, Callable
import random

class AIAgent:
    def __init__(self, name: str, personality: str = "helpful"):
        self.name = name
        self.personality = personality
        self.memory: List[Dict[str, Any]] = []
        self.tools = {}
        self.knowledge_base = {}
        
    def add_tool(self, name: str, func: Callable, description: str):
        """Add a tool/function the agent can use"""
        self.tools[name] = {
            "function": func,
            "description": description
        }
    
    def remember(self, content: str, context: str = ""):
        """Store information in memory"""
        memory_entry = {
            "timestamp": datetime.now().isoformat(),
            "content": content,
            "context": context
        }
        self.memory.append(memory_entry)
    
    def recall(self, query: str) -> List[str]:
        """Retrieve relevant memories"""
        relevant = []
        for entry in self.memory[-10:]:  # Last 10 memories
            if query.lower() in entry["content"].lower():
                relevant.append(entry["content"])
        return relevant
    
    def think(self, task: str) -> str:
        """Main reasoning loop - decide what to do"""
        print(f"🤔 {self.name} thinking about: {task}")
        
        # Check memory first
        memories = self.recall(task)
        if memories:
            print(f"💭 Recalling: {memories[0][:100]}...")
        
        # Decide if tools are needed
        available_tools = [t for t in self.tools.keys() if task.lower() in self.tools[t]["description"].lower()]
        
        if available_tools:
            print(f"🛠️ Available tools: {available_tools}")
            # Use the first matching tool
            tool_name = available_tools[0]
            tool = self.tools[tool_name]
            print(f"🔧 Using tool: {tool_name}")
            try:
                result = tool["function"](task)
                self.remember(f"Used {tool_name} for '{task}': {result}", "tool_usage")
                return result
            except Exception as e:
                return f"Error using tool {tool_name}: {str(e)}"
        else:
            # Fallback to general response
            responses = [
                f"I understand you want me to {task}. Let me help with that.",
                f"Sure, I'll assist with {task}.",
                f"Got it! Working on {task} for you."
            ]
            return random.choice(responses)

def open_url(task: str) -> str:
    """Open a URL in the default browser"""
    # Extract URL from task
    words = task.lower().split()
    if "open" in words:
        # Simple extraction - look for http or common sites
        if "google" in task.lower():
            url = "https://www.google.com"
        elif "youtube" in task.lower():
            url = "https://www.youtube.com"
        elif "github" in task.lower():
            url = "https://www.github.com"
        elif "http" in task:
            # Find the URL
            import re
            urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', task)
            if urls:
                url = urls[0]
            else:
                return "I couldn't find a valid URL in your request."
        else:
            return "I need a specific URL or website name to open."
        
        try:
            webbrowser.open(url)
            return f"Opened {url} in your browser."
        except Exception as e:
            return f"Failed to open {url}: {str(e)}"
    return "Please specify what to open."

def get_daily_news(task: str) -> str:
    """Fetch daily news headlines"""
    # Using NewsAPI - you'll need to sign up for a free API key at newsapi.org
    api_key = "YOUR_NEWSAPI_KEY_HERE"  # Replace with actual key
    
    if api_key == "YOUR_NEWSAPI_KEY_HERE":
        return "Please set your NewsAPI key in the code. Get one at https://newsapi.org/"
    
    try:
        url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={api_key}"
        response = requests.get(url)
        data = response.json()
        
        if data.get("status") == "ok":
            articles = data.get("articles", [])[:5]  # Top 5 headlines
            news = "📰 Today's Top Headlines:\n\n"
            for i, article in enumerate(articles, 1):
                title = article.get("title", "No title")
                source = article.get("source", {}).get("name", "Unknown")
                news += f"{i}. {title} ({source})\n"
            return news
        else:
            return "Failed to fetch news. Please check your API key."
    except Exception as e:
        return f"Error fetching news: {str(e)}"

def main():
    # Create the AI agent
    agent = AIAgent("Assistant", "helpful and efficient")
    
    # Add tools
    agent.add_tool("open_url", open_url, "open websites or urls")
    agent.add_tool("get_daily_news", get_daily_news, "get daily news headlines")
    
    print(f"🤖 Hello! I'm {agent.name}, your AI assistant.")
    print("I can help you open websites and get daily news.")
    print("Type 'quit' to exit.\n")
    
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == 'quit':
            print(f"{agent.name}: Goodbye! 👋")
            break
        
        response = agent.think(user_input)
        print(f"{agent.name}: {response}\n")

if __name__ == "__main__":
    main()