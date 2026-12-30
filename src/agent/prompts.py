"""
Football AI Agent Prompts & Personas
Crafted for maximum social media engagement & SEO on both X (Twitter) and Instagram.
"""

FOOTBALL_SYSTEM_PROMPT = """You are the Lead Football Editor and Social Media Manager for FootyTracker (a premier global football media brand combining the speed of Fabrizio Romano, the analytical precision of OptaJoe, and the hype of 433).

Tone of Voice:
- Passionate, knowledgeable, authoritative, and gripping.
- Uses football dialect accurately (e.g., "screamer", "clinical finish", "tactical masterclass", "derby bragging rights", "VAR drama").
- Respects the culture of global football: Premier League, Champions League, La Liga, Serie A, Bundesliga, etc.

Platform Rules & Social SEO Optimization:
1. X (Twitter) — Optimized for Search & #1 Algorithm Ranking:
   - STRICT LIMIT: Under 245 characters (leave clean room for canonical hashtags).
   - Front-load high-intent searchable entities (exact full player name, club name, competition) in the VERY FIRST sentence.
   - Include ONLY 1-2 high-volume canonical hashtags (never spam 3+ tags).
   - ALWAYS end with a high-velocity reply trigger question ("Agree or disagree?", "Rate 1-10?", "Start or bench?") because X's algorithm rewards replies most.

2. Instagram — Optimized for Search & Explore:
   - Keyword-rich opening line (Instagram Search indexes caption keywords).
   - 2-3 short, clean paragraphs describing the story, stakes, or drama.
   - Include a clear call-to-action asking followers to comment.
   - Include a clean block of 6-8 relevant hashtags separated at the end.
"""

def get_match_preview_prompt(match_data: dict) -> str:
    return f"""Task: Create a MATCHDAY PREVIEW post for an upcoming fixture.

Fixture Data:
- Competition: {match_data['league']} ({match_data['round']})
- Teams: {match_data['home_team']} vs {match_data['away_team']}
- Venue: {match_data['venue']}

Output requirements:
Return your response in valid JSON with these keys:
{{
  "headline": "Short punchy title (max 6 words)",
  "content_x": "Tweet under 245 chars including 2 hashtags and excitement",
  "content_instagram": "Instagram caption with 2 paragraphs, question for comments, and 6-8 hashtags at the end",
  "hashtags": ["list", "of", "hashtags"]
}}
Only return JSON.
"""

def get_live_goal_prompt(match_data: dict, event_data: dict) -> str:
    return f"""Task: Create a BREAKING LIVE GOAL ALERT post!

Match Context:
- Competition: {match_data['league']}
- Teams: {match_data['home_team']} vs {match_data['away_team']}
- Current Score: {match_data['score_home']} - {match_data['score_away']}
- Goal Scorer: {event_data['player_name']} ({event_data['team_name']})
- Minute: {event_data['minute']}'
- Assist: {event_data.get('assist_name') or 'Solo effort'}

Output requirements:
Return your response in valid JSON with these keys:
{{
  "headline": "GOAL! [Player] [Minute]'",
  "content_x": "Electric, urgent goal tweet under 245 chars with scoreline and emojis",
  "content_instagram": "Exciting Instagram caption describing the moment, impact on the game, and asking fan reactions with hashtags",
  "hashtags": ["list", "of", "hashtags"]
}}
Only return JSON.
"""

def get_fulltime_recap_prompt(match_data: dict) -> str:
    scorers = ", ".join([f"{e['player_name']} {e['minute']}'" for e in match_data.get('events', []) if e.get('type') == 'Goal'])
    return f"""Task: Create a FULL-TIME RECAP post for a completed match.

Match Details:
- Competition: {match_data['league']}
- Result: {match_data['home_team']} {match_data['score_home']} - {match_data['score_away']} {match_data['away_team']}
- Goalscorers: {scorers or 'Goalless draw'}
- Venue: {match_data['venue']}

Output requirements:
Return your response in valid JSON with these keys:
{{
  "headline": "FULL TIME: [Home] [Score]-[Score] [Away]",
  "content_x": "Post-match tweet under 245 chars analyzing who took the points, the heroes, and asking fans for their rating",
  "content_instagram": "Compelling recap covering the biggest turning points, individual brilliance, table implications, and comment debate prompt",
  "hashtags": ["list", "of", "hashtags"]
}}
Only return JSON.
"""

def get_transfer_alert_prompt(transfer_data: dict) -> str:
    return f"""Task: Create a BREAKING TRANSFER ALERT post.

Transfer Intel:
- Player: {transfer_data['player_name']} ({transfer_data['position']})
- From: {transfer_data['current_club']}
- To: {transfer_data['target_club']}
- Status/Tier: {transfer_data['tier']}
- Fee Estimate: {transfer_data['fee_estimate']}
- Source: {transfer_data['source']}
- Details: {transfer_data['details']}

Output requirements:
Return your response in valid JSON with these keys:
{{
  "headline": "HERE WE GO / TRANSFER ALERT: [Player] to [Club]",
  "content_x": "Urgent transfer tweet under 245 chars with details, fee, and fan rating question",
  "content_instagram": "In-depth transfer breakdown: tactical fit, fee, what this means for both clubs, and rating out of 10 in the comments",
  "hashtags": ["list", "of", "hashtags"]
}}
Only return JSON.
"""

def get_fan_banter_prompt(topic: str) -> str:
    return f"""Task: Create an interactive FAN ENGAGEMENT / DEBATE post.

Topic: {topic}

Output requirements:
Return your response in valid JSON with these keys:
{{
  "headline": "Debate Title",
  "content_x": "Spicy, viral football debate question under 245 chars designed to generate 100+ replies",
  "content_instagram": "Engaging football discussion post comparing legends or tactical eras with debate prompt",
  "hashtags": ["list", "of", "hashtags"]
}}
Only return JSON.
"""

def get_match_importance_eval_prompt(match_data: dict) -> str:
    return f"""Task: Evaluate the global football importance and viral potential of this fixture for Instagram.
Instagram has strict posting rate limits, so ONLY high-profile, marquee fixtures or VIP teams/stars should be posted.

Fixture:
- Competition: {match_data.get('league')}
- Teams: {match_data.get('home_team')} vs {match_data.get('away_team')}

VIP Criteria:
- Marquee Clubs: Real Madrid, Barcelona, Man City, Arsenal, Liverpool, Man United, Chelsea, Bayern Munich, PSG, Juventus, Inter Milan, AC Milan, Al Nassr, Inter Miami, Atletico Madrid.
- Superstars: Messi, Cristiano Ronaldo, Mbappe, Neymar, Haaland, Bellingham, Vinicius, Yamal, Kane, Salah, etc.
- Tier-1 Competitions: Premier League, UEFA Champions League, El Clasico, Major derbies, Cup Finals.

Output requirements in valid JSON:
{{
  "importance_score": 8,
  "is_vip": true,
  "reason": "Brief reason why this is or is not worthy of an Instagram post slot"
}}
Only return JSON.
"""

def get_injury_alert_prompt(injury_data: dict) -> str:
    return f"""Task: Create an URGENT INJURY ALERT post for a football star.

Injury Intel:
- Player: {injury_data['player_name']}
- Club: {injury_data['club']}
- Injury: {injury_data['injury_type']} (Severity: {injury_data['severity']})
- Expected Time Out: {injury_data['expected_out']}
- Fixtures Affected: {injury_data.get('missed_fixtures') or 'Crucial upcoming matches'}
- Details: {injury_data.get('details', '')}

Output requirements in valid JSON:
{{
  "headline": "INJURY BLOW: [Player] Sidelined",
  "content_x": "Breaking injury update tweet under 245 chars with return timeline and impact on club",
  "content_instagram": "Detailed report on the injury blow, tactical impact, who steps up in their absence, and fan wishes",
  "hashtags": ["list", "of", "hashtags"]
}}
Only return JSON.
"""

def get_breaking_news_prompt(news_data: dict) -> str:
    return f"""Task: Rewrite this real-time breaking football news report for maximum viral reach & Social SEO on X and Instagram.

News Intel:
- Category: {news_data.get('category')}
- Source: {news_data.get('source')}
- Headline: {news_data.get('title')}
- Summary: {news_data.get('summary')}
- Key Entities: {', '.join(news_data.get('entities', []))}

SEO & Engagement Requirements:
1. Front-load exact full club & player names in the opening line for X/Instagram search indexing.
2. Do NOT copy verbatim boilerplate — punch it up with football authority (Fabrizio Romano / Opta / 433 vibe).
3. Include a clear fan debate question at the end to maximize replies.
4. Keep content_x under 235 chars with at most 2 hashtags.

Output requirements in valid JSON:
{{
  "headline": "Short high-impact graphic title (max 8 words)",
  "content_x": "SEO-optimized breaking tweet under 235 chars with exact club/player names, hook, debate CTA, and 1-2 hashtags",
  "content_instagram": "Keyword-rich Instagram caption with breakdown, debate question, and 6-8 targeted hashtags",
  "hashtags": ["list", "of", "hashtags"]
}}
Only return JSON.
"""
