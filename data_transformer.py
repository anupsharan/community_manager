import re
from urllib.parse import urlparse
from datetime import date


def get_domain_from_url(url: str) -> str:
   """Extracts the base domain (e.g., 'reddit.com') from a URL."""
   if not url or "Not specified" in url:
       return "unknown"
   try:
       return urlparse(url).netloc.replace("www.", "")
   except Exception:
       return "unknown"


def get_priority_score(priority_text: str) -> int:
   """Assigns a numeric score based on keywords in the priority text."""
   priority_lower = priority_text.lower()
   if "critical" in priority_lower:
       return 4
   if "high" in priority_lower or "major" in priority_lower:
       return 3
   if "medium" in priority_lower:
       return 2
   if "low" in priority_lower or "balance" in priority_lower or "sentiment" in priority_lower:
       return 1
   return 1 # Default to low priority


def parse_lowlights_result(result_string: str) -> list[dict]:
   """Parses the string output from the lowlights agent."""
   parsed_items = []
  
   # --- NEW, MORE FLEXIBLE REGEX ---
   # This now looks for: (number). (optional spaces) **(Priority Text)** : (Summary) - (Description)
   #                      (newline) (indent) Source: (URL)
   pattern = re.compile(
       r"\d+\.\s+\*\*(.*?)\*\*\s*:\s*(.*?)\s*-\s*(.*?)\n\s*Source:\s*(https?://[^\s]+|.*Not specified.*)",
       re.MULTILINE
   )
  
   issues_section = result_string.split("Prioritized Issues")
   if len(issues_section) < 2:
       return []


   for match in pattern.finditer(issues_section[1]):
       # Group 1: Priority Text (e.g., "Critical", "Critical Error", "Major Bug")
       # Group 2: Summary (e.g., "Game stuck on black screen")
       # Group 3: Description (e.g., "Players are experiencing a...")
       # Group 4: Source URL
       priority_text, summary, description, source_url = match.groups()
      
       parsed_items.append({
           "view": f"{summary.strip()} - {description.strip()}",
           "score": get_priority_score(priority_text.strip()), # Use new scoring function
           "source_url": source_url.strip()
       })
   return parsed_items


def parse_highlights_result(result_string: str) -> list[dict]:
   """Parses the string output from the highlights agent."""
   parsed_items = []


   # --- NEW, MORE FLEXIBLE REGEX ---
   # This now looks for: (number). (optional spaces) **(Summary)** - (Description)
   #                      (newline) (indent) Source: (URL)
   pattern = re.compile(
       r"\d+\.\s+\*\*(.*?)\*\*\s*-\s*(.*?)\n\s*Source:\s*(https?://[^\s]+|.*Not specified.*)",
       re.MULTILINE
   )


   highlights_section = result_string.split("Player Highlights")
   if len(highlights_section) < 2:
       return []


   for match in pattern.finditer(highlights_section[1]):
       # Group 1: Summary (e.g., "Taking and sharing photos with Pokémon")
       # Group 2: Description (e.g., "Players express love for the game...")
       # Group 3: Source URL
       summary, description, source_url = match.groups()
      
       parsed_items.append({
           "view": f"{summary.strip()} - {description.strip()}",
           "score": None, # Highlights don't have a score
           "source_url": source_url.strip()
       })
   return parsed_items


def transform_for_bigquery(game_name: str, process_date: date, parsed_highlights: list[dict], parsed_lowlights: list[dict]) -> dict:
   """
   Transforms parsed data into the final BigQuery row structure.
   """
   all_feedback_by_source = {}


   # Process highlights
   for item in parsed_highlights:
       domain = get_domain_from_url(item['source_url'])
       feedback_item = {
           "positive_view": item['view'],
           "positive_score": item['score'],
           "negative_view": None,
           "negative_score": None
       }
       all_feedback_by_source.setdefault(domain, []).append(feedback_item)


   # Process lowlights
   for item in parsed_lowlights:
       domain = get_domain_from_url(item['source_url'])
       feedback_item = {
           "positive_view": None,
           "positive_score": None,
           "negative_view": item['view'],
           "negative_score": item['score']
       }
       all_feedback_by_source.setdefault(domain, []).append(feedback_item)


   # Build the 'sources' array
   sources_list = []
   for domain, feedback_list in all_feedback_by_source.items():
       if domain == "unknown": # Skip items with no source
           continue
       sources_list.append({
           "source_channel": domain,
           "feedback": feedback_list
       })


   # Build the final row object
   bq_row = {
       "notion_id": None,
       "notion_date": process_date.isoformat(),
       "app_name": game_name,
       "sources": sources_list
   }
  
   return bq_row
