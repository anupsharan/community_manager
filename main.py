

from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from datetime import date
from data_transformer import parse_lowlights_result, parse_highlights_result, transform_for_bigquery
from bigquery_client import insert_sentiment_data, query_sentiment_for_game
from agents import (
   run_lowlights_agent,
   run_highlights_agent,
   run_game_glimpse_agent,
   run_slack_poster_agent,
   run_weekly_summary_agent  # <-- Add this
)
from prompts import POSITIVE_SUMMARY_PROMPT, NEGATIVE_SUMMARY_PROMPT


app = FastAPI()
templates = Jinja2Templates(directory="templates")




# --- Add your Slack Channel ID here ---
SLACK_CHANNEL_ID = "#your-channel-name"


GAME_NAME_MAP = {
   "pgo": "Pokemon GO",
   "mhn": "Monster Hunter Now",
   "pikmin": "Pikmin Bloom",
   "bingo": "Bingo-Bash",
   "monopoly": "Monopoly Go",
   "dice": "Dice With Buddies",
   "marvel": "Marvel Strike Force",
   "wwe": "WWW Champions"
}


def get_game_names():
   try:
       with open("game_names.txt", "r") as f:
           return [line.strip() for line in f.readlines() if line.strip()]
   except FileNotFoundError:
       return ["Pokemon GO", "Monster Hunter", "Pikmin Bloom"]






@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
   game_list = get_game_names()
   return templates.TemplateResponse(request=request, name="index.html", context={"games": game_list})






# --- Endpoint for the Web UI (No Changes) ---


@app.post("/get_updates/{game_name}")
async def get_updates(game_name: str):
   if not game_name:
       raise HTTPException(status_code=400, detail="Game name required.")


   try:
       game_glimpse_result = run_game_glimpse_agent(game_name)
       lowlights_result = run_lowlights_agent(game_name)
       highlights_result = run_highlights_agent(game_name)
      
       return JSONResponse(content={
           "game_glimpse": game_glimpse_result,
           "lowlights": lowlights_result,
           "highlights": highlights_result
       })


   except Exception as e:
       print(f"An error occurred in main.py: {e}")
       raise HTTPException(status_code=500, detail=str(e))






######### --- NEW: Background task function for BigQuery insertion ---




def run_sentiment_analysis_for_all_games():
   """
   Background task to fetch data for all games and insert into BigQuery.
   """
   print("--- Starting Background Sentiment Analysis for all games ---")
   game_list = get_game_names()
   today = date.today()
  
   for game in game_list:
       print(f"\n[BG Task] Processing: {game}")
       try:
           # 1. Run agents
           print(f"[BG Task] Running agents for {game}...")
           lowlights_str = run_lowlights_agent(game)
           highlights_str = run_highlights_agent(game)
          
           # --- VITAL DEBUG LOGS ---
           print("="*40)
           print(f"[BG Task] RAW LOWLIGHTS for {game}:\n{lowlights_str}")
           print("="*40)
           print(f"[BG Task] RAW HIGHLIGHTS for {game}:\n{highlights_str}")
           print("="*40)
          
           # 2. Parse text results
           print(f"[BG Task] Parsing results for {game}...")
           parsed_lowlights = parse_lowlights_result(lowlights_str)
           parsed_highlights = parse_highlights_result(highlights_str)


           # --- VITAL DEBUG LOGS ---
           print(f"[BG Task] PARSED LOWLIGHTS for {game}: {parsed_lowlights}")
           print(f"[BG Task] PARSED HIGHLIGHTS for {game}: {parsed_highlights}")


           # 3. Transform for BQ
           # *** BUG FIX: Was passing parsed_lowlights twice! ***
           bq_row = transform_for_bigquery(game, today, parsed_highlights, parsed_lowlights)
          
           # --- VITAL DEBUG LOG ---
           print(f"[BG Task] FINAL BQ ROW for {game}: {bq_row}")


           # 4. Insert into BQ (only if there is data to insert)
           if bq_row["sources"]:
               print(f"[BG Task] Attempting BQ insertion for {game}...")
               insert_sentiment_data(bq_row)
               # print(f"[BG Task] Queued BQ insertion for {game}.") # This line is redundant with BQ client
           else:
               print(f"[BG Task] No sources found for {game}. Skipping insertion.")
              
       except Exception as e:
           # This will catch any other error (like BQ schema issues)
           print(f"[BG Task] FAILED to process {game}: {e}")
          
   print("\n--- Background Sentiment Analysis Task Finished ---")
######### --- NEW: Endpoint to trigger the background task ---


@app.post("/run-sentiment-analysis")
async def trigger_sentiment_analysis(background_tasks: BackgroundTasks):
   """
   Triggers the background task to analyze all games and send data to BigQuery.
   This endpoint returns an immediate response.
   """
   print("Received request to run sentiment analysis.")
   background_tasks.add_task(run_sentiment_analysis_for_all_games)
   return JSONResponse(content={
       "status": "success",
       "message": "Background sentiment analysis for all games has been started."
   })




######### --- Endpoint for Scheduled Slack Notifications ---
@app.get("/send-glitch-report/{game_name}")
async def send_glitch_report(game_name: str):
   """
   This endpoint generates the GlitchWatch report for a game and sends it to Slack.
   """
   print(f"Received request to send GlitchWatch report for {game_name} to Slack.")
   if not game_name:
       raise HTTPException(status_code=400, detail="Game name required.")


   try:
       # 1. Generate the lowlights report
       lowlights_result = run_lowlights_agent(game_name)
      
       if not lowlights_result:
           return JSONResponse(content={"message": "GlitchWatch report was empty. No message sent."})


       # 2. Format the message and send to Slack
       slack_message = f"🚨 GlitchWatch Report for {game_name} 🚨\n\n{lowlights_result}"
       slack_result = run_slack_poster_agent(message=slack_message, channel_id=SLACK_CHANNEL_ID)


       return JSONResponse(content={
           "status": "success",
           "message": f"GlitchWatch report for {game_name} sent to Slack.",
           "slack_response": slack_result
       })


   except Exception as e:
       print(f"An error occurred in send_glitch_report: {e}")
       raise HTTPException(status_code=500, detail=str(e))
  


@app.get("/get-sentiment-summary/{game_short_name}", response_class=HTMLResponse)
async def get_sentiment_summary(request: Request, game_short_name: str):
   """
   Fetches sentiment data for a game from the last 7 days from BigQuery
   and generates a positive and negative summary.
   """
   print(f"Received request for 7-day summary: {game_short_name}")
  
   # 1. Find the full game name
   full_name = GAME_NAME_MAP.get(game_short_name.lower())
   if not full_name:
       raise HTTPException(status_code=404, detail=f"Game short name '{game_short_name}' not found.")
  
   print(f"Mapping {game_short_name} to {full_name}")


   try:
       # 2. Query BigQuery for the raw text
       positive_text, negative_text = query_sentiment_for_game(full_name, days_ago=7)
      
       positive_summary = ""
       negative_summary = ""


       if not positive_text and not negative_text:
           positive_summary = "No data found for this game in the last 7 days."
           negative_summary = "No data found for this game in the last 7 days."
       else:
           # 3. Generate summaries using the LLM
           print(f"Generating positive summary for {full_name}...")
           positive_summary = run_weekly_summary_agent(
               game_name=full_name,
               feedback_text=positive_text,
               prompt_template=POSITIVE_SUMMARY_PROMPT
           )
          
           print(f"Generating negative summary for {full_name}...")
           negative_summary = run_weekly_summary_agent(
               game_name=full_name,
               feedback_text=negative_text,
               prompt_template=NEGATIVE_SUMMARY_PROMPT
           )


       # 4. Return the TEMPLATE response
       return templates.TemplateResponse(
           request=request,
           name="summary.html",  # <-- The new template file
           context={
               "game_name": full_name,
               "positive_summary": positive_summary,
               "negative_summary": negative_summary
           }
       )


   except Exception as e:
       print(f"An error occurred in get_sentiment_summary: {e}")
       raise HTTPException(status_code=500, detail=str(e))
