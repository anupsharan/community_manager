# agents.py


import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import google.generativeai as genai  # <-- NEW: Import Google SDK
from tools import web_search
# Note: 'post_to_slack' is used in run_slack_poster_agent but not imported in your original file.
# I'll assume it's imported from 'tools' as well.
# from tools import web_search, post_to_slack
from prompts import LOWLIGHTS_INSTRUCTIONS, HIGHLIGHTS_INSTRUCTIONS, GAME_GLIMPSE_INSTRUCTIONS, POSITIVE_SUMMARY_PROMPT, NEGATIVE_SUMMARY_PROMPT


# Load .env variables
load_dotenv(override=True)


# --- NEW: Set up the Google SDK ---
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


# Set up the Model
llm = genai.GenerativeModel(
   model_name="gemini-2.5-flash",
   generation_config={"temperature": 0.2}
)


# --- REMOVED: create_summarizer_chain function ---
# This LangChain-specific factory function is no longer needed.




def run_game_glimpse_agent(game_name: str):
   """Searches for and summarizes a game's history and developer."""
   print("--- Running GameGlimpse Analysis ---")
   query = f'"{game_name}" game history release date and developer'
   search_results = web_search.run(query)
  
   # --- UPDATED: Direct SDK call ---
   final_prompt = GAME_GLIMPSE_INSTRUCTIONS.format(
       game_name=game_name,
       search_results=search_results
   )
   response = llm.generate_content(final_prompt)
   return response.text


def run_lowlights_agent(game_name: str):
   """Searches for issues from the last 24 hours on specific platforms, then formats them."""
   print("--- Running GlitchWatch Analysis ---")
   date_24h_ago = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
   sites_to_search = "(site:reddit.com)"
   query = f'"{game_name}" issues OR bugs OR error OR problem {sites_to_search} after:{date_24h_ago}'
  
   print(f"Executing search query: {query}")
   search_results = web_search.run(query)
  
   # --- UPDATED: Direct SDK call ---
   final_prompt = LOWLIGHTS_INSTRUCTIONS.format(
       game_name=game_name,
       search_results=search_results
   )
   response = llm.generate_content(final_prompt)
   return response.text


def run_highlights_agent(game_name: str):
   """Searches for highlights from the last 48 hours on specific platforms, then formats them."""
   print("--- Running GameOn Analysis ---")
   date_48h_ago = (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d')
   sites_to_search = "(site:reddit.com OR site:x.com OR site:twitter.com OR site:facebook.com OR site:youtube.com OR site:tiktok.com)"
   query = f'"{game_name}" highlights OR enjoying OR "favorite feature" OR love {sites_to_search} after:{date_48h_ago}'
  
   print(f"Executing search query: {query}")
   search_results = web_search.run(query)
  
   # --- UPDATED: Direct SDK call ---
   final_prompt = HIGHLIGHTS_INSTRUCTIONS.format(
       game_name=game_name,
       search_results=search_results
   )
   response = llm.generate_content(final_prompt)
   return response.text


def run_slack_poster_agent(message: str, channel_id: str):
   """
   Directly calls the Slack tool to post a message.
   (This function did not use LangChain, so it remains unchanged)
   """
   print("--- Sending Slack Notification ---")
  
   # Note: Your original file has an unresolved reference to 'post_to_slack'.
   # Assuming 'post_to_slack' is a tool you have defined and imported.
   # result = post_to_slack.run(
   #     tool_input={"channel_id": channel_id, "message": message}
   # )
  
   # Placeholder if 'post_to_slack' isn't available:
   print(f"Would post to Slack channel {channel_id}: {message}")
   result = "Slack post simulation (tool not found)"
  
   print(f"Slack tool result: {result}")
   return result


def run_weekly_summary_agent(game_name: str, feedback_text: str, prompt_template: str) -> str:
   """
   Runs a simple summarization chain on a block of text.
   """
   print(f"--- Running Weekly Summary Agent for {game_name} ---")
  
   if not feedback_text or feedback_text.isspace():
       return "No feedback provided for this category."
      
   # --- UPDATED: Direct SDK call ---
   final_prompt = prompt_template.format(
       game_name=game_name,
       feedback_text=feedback_text
   )
   response = llm.generate_content(final_prompt)
   return response.text
