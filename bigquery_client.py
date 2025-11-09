import os
from google.cloud import bigquery
from google.cloud.bigquery import QueryJobConfig
from datetime import datetime, timedelta


# --- Configuration ---
BIGQUERY_TABLE_ID = os.environ.get("BIGQUERY_TABLE_ID", "community_manager.sentiment")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SERVICE_ACCOUNT_FILE = os.path.join(BASE_DIR, "chabhi.json")


try:
   if not os.path.exists(SERVICE_ACCOUNT_FILE):
       raise FileNotFoundError(
           f"Service account key not found. Looked at: {SERVICE_ACCOUNT_FILE}\n"
           "Make sure 'chabhi.json' is in the same directory as your main.py and bigquery_client.py."
       )
  
   client = bigquery.Client.from_service_account_json(SERVICE_ACCOUNT_FILE)
   print(f"BigQuery client initialized from {SERVICE_ACCOUNT_FILE}. Target table: {BIGQUERY_TABLE_ID}")


except Exception as e:
   print(f"Could not initialize BigQuery client. Error: {e}")
   client = None




def insert_sentiment_data(row_data: dict):
   """
   Inserts a single row (as a dict) into the BigQuery sentiment table.
   """
   if not client:
       print("BigQuery client is not available. Skipping insertion.")
       return


   rows_to_insert = [row_data]
  
   try:
       errors = client.insert_rows_json(BIGQUERY_TABLE_ID, rows_to_insert)
       if not errors:
           print(f"✅ Successfully inserted data for {row_data.get('app_name')}")
       else:
           print(f"⚠️ Encountered errors while inserting rows for {row_data.get('app_name')}: {errors}")
   except Exception as e:
       print(f"❌ An error occurred during BigQuery insertion: {e}")




def query_sentiment_for_game(game_name: str, days_ago: int = 7) -> tuple[str, str]:
   """
   Queries BigQuery for all positive and negative views for a specific game
   from the last N days and returns them as two concatenated strings.
   """
   if not client:
       print("BigQuery client is not available. Skipping query.")
       return "", ""


   start_date = datetime.now() - timedelta(days=days_ago)


   QUERY = f"""
       SELECT
         f.positive_view,
         f.negative_view
       FROM
         `{BIGQUERY_TABLE_ID}` AS t,
         UNNEST(t.sources) AS s,
         UNNEST(s.feedback) AS f
       WHERE
         t.app_name = @game_name
         AND t.notion_date >= @start_date
   """


   # Use ScalarQueryParameter for modern BigQuery clients
   job_config = QueryJobConfig(
       query_parameters=[
           bigquery.ScalarQueryParameter("game_name", "STRING", game_name),
           bigquery.ScalarQueryParameter("start_date", "DATE", start_date.date()),
       ]
   )


   print(f"🔍 Querying BigQuery for '{game_name}' data since {start_date.date()}...")


   positive_views = []
   negative_views = []


   try:
       query_job = client.query(QUERY, job_config=job_config)
      
       for row in query_job.result():
           if row.positive_view:
               positive_views.append(row.positive_view)
           if row.negative_view:
               negative_views.append(row.negative_view)
      
       print(f"✅ Found {len(positive_views)} positive and {len(negative_views)} negative views.")


       return "\n".join(positive_views), "\n".join(negative_views)


   except Exception as e:
       print(f"❌ An error occurred during BigQuery query: {e}")
       return "", ""
