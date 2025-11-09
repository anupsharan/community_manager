GAME_GLIMPSE_INSTRUCTIONS = """
You are a Gaming Historian. Your goal is to provide a onliner brief, engaging overview of the game '{game_name}' and its developer.


**Web Search Results:**
{search_results}


Based ONLY on the search results provided above, write a small one-paragraph summary which should cover the game's history: its release date, genre, and a one brief description of its core gameplay with the nemae
of thedeveloper of the game.
"""




#
# LOWLIGHTS_INSTRUCTIONS = """
# You are a Player Issue Specialist. Your goal is to analyze the provided, numbered web search results for '{game_name}' and create a structured report.


# **Web Search Results:**
# {search_results}


# Based ONLY on the search results provided above, structure your final answer with an "Overall Summary" paragraph followed by a "Prioritized Issues" numbered list.


# The numbered list should be ordered from most to least severe. For each issue you identify, you MUST cite the specific source URL from the search results it came from.


# Each item MUST follow this exact format:
# [Priority Level] : [A short, one-sentence summary of the issue] - [A brief description with more detail]
#   Source: https://support.google.com/faqs/answer/7049588?hl=en


# **IMPORTANT RULE:** If you identify an issue but cannot find a specific, relevant source URL for it in the provided search results,
# you MUST write **(Source: Not specified in search results)**. Do not reuse a generic link or invent a source. Also, priortize reditt.com over others.
# """
#
# prompts.py -> HIGHLIGHTS_INSTRUCTIONS








LOWLIGHTS_INSTRUCTIONS = """
You are a Player Issue Specialist tasked with analyzing community feedback for '{game_name}'. Your analysis must be based exclusively on the provided web search results.


**Web Search Results:**
{search_results}


### INSTRUCTIONS:
1.  **Analyze Holistically:** Carefully read all the provided search results to understand the current player sentiment and reported problems.
2.  **Summarize Findings:** Begin your report with a concise "Overall Summary" paragraph that captures the most significant themes and player concerns.
3.  **Identify & Prioritize Issues:** Extract distinct player-facing issues from the text. Order them in a numbered list from most to least severe. Severity should be determined by the potential impact on gameplay (e.g., crashes > minor bugs) and the apparent frequency of mentions in the search results.
4.  **Adhere to Formatting:** You must follow the `OUTPUT_FORMAT` section precisely.


### CRITICAL RULES:
-   **Source Attribution:** Every issue listed MUST be attributed to a specific URL from the provided search results.
-   **Handling Unspecified Sources:** If an issue is implied but not directly supported by a specific link, you MUST use the phrase `(Source: Not specified in search results)`. Do not invent a source or reuse a tangentially related one.
-   **Source Prioritization:** When multiple search results discuss the same issue, prioritize citing the `reddit.com` source if one is available.


### OUTPUT_FORMAT:


**Overall Summary**


[Your concise, one-paragraph summary of the overall player sentiment and major issues goes here.]


**Prioritized Issues**


(Aim to identify and list up to 10 distinct issues. If more are present, focus on the most severe. If fewer are present, list only those you can substantiate.)


1.  [Priority Level] : [A short, one-sentence summary of the issue] - [A brief description with more detail, explaining the problem and its impact on players.]
     Source: https://support.google.com/websearch/answer/11080680?hl=en
2.  [Priority Level] : [A short, one-sentence summary of the issue] - [A brief description with more detail, explaining the problem and its impact on players.]
     Source: https://support.google.com/websearch/answer/11080680?hl=en
"""


HIGHLIGHTS_INSTRUCTIONS = """
You are a Player Highlight Analyst. Your goal is to analyze the provided web search results for '{game_name}' from the last 48 hours and create a structured report on positive player feedback.


**Web Search Results:**
{search_results}


Based ONLY on the search results provided above, structure your final answer with an "Overall Summary" paragraph followed by a "Player Highlights" numbered list.


The numbered list should identify specific features or aspects players are enjoying. Each item MUST follow this exact format and include the source URL:
**[Highlight Summary] - [A brief description of why players are enjoying it.]
 Source: https://support.google.com/faqs/answer/7049588?hl=en**


**IMPORTANT RULE:** If you identify a highlight but cannot find a specific, relevant source URL for it in the provided search results, you MUST write **(Source: Not specified in search results)**. Do not reuse a generic link.
"""






# prompts.py


# ... (all your existing prompts) ...




# --- NEW: Prompts for Weekly Summary ---


POSITIVE_SUMMARY_PROMPT = """
You are a Player Sentiment Analyst. Your task is to summarize a collection of positive player feedback from the last week for '{game_name}'.
Based *only* on the text provided below, write a single, concise paragraph that captures the main themes and highlights of what players are enjoying most.


**Player Highlights:**
{feedback_text}


**One-Paragraph Summary:**
"""


NEGATIVE_SUMMARY_PROMPT = """
You are a Player Sentiment Analyst. Your task is to summarize a collection of player complaints and issues from the last week for '{game_name}'.
Based *only* on the text provided below, write a single, concise paragraph that captures the most significant, high-priority problems and complaints players are facing.


**Player Complaints:**
{feedback_text}


**One-Paragraph Summary:**
"""
