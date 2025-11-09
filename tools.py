import os
import requests
import json
from langchain.tools import tool
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError


@tool
def web_search(query: str) -> str:
   """Performs a web search for recent discussions about a topic."""
   # ... (existing web_search code remains unchanged)
   serper_api_key = os.getenv("SERPER_API_KEY")
   if not serper_api_key:
       return "Error: SERPER_API_KEY is not set."
   url = "https://google.serper.dev/search"
   payload = json.dumps({"q": query})
   headers = {'X-API-KEY': serper_api_key, 'Content-Type': 'application/json'}
   try:
       response = requests.post(url, headers=headers, data=payload)
       response.raise_for_status()
       results = response.json()
       snippets = [
           f"Search Result {i+1}:\nTitle: {item.get('title', 'N/A')}\nSnippet: {item.get('snippet', 'N/A')}\nSource: {item.get('link', 'N/A')}"
           for i, item in enumerate(results.get("organic", [])[:5])
       ]
       return "\n\n---\n\n".join(snippets) if snippets else "No relevant results found."
   except Exception as e:
       return f"An unexpected error occurred during web search: {e}"


@tool
def post_to_slack(channel_id: str, message: str) -> str:
   """Posts a message to a specific Slack channel."""
   slack_token = os.getenv("SLACK_BOT_TOKEN")
   if not slack_token:
       return "Error: SLACK_BOT_TOKEN environment variable not set."


   client = WebClient(token=slack_token)
   try:
       response = client.chat_postMessage(channel=channel_id, text=message)
       return "Message posted successfully to Slack."
   except SlackApiError as e:
       return f"Error posting to Slack: {e.response['error']}"




# Update the list of tools
available_tools = [web_search, post_to_slack]
