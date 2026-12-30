import json
import re
from typing import Optional, Dict, Any, List
import os
from src.data.models import Match, MatchEvent, TransferNews, InjuryNews, SocialPost
from src.agent.prompts import (
    FOOTBALL_SYSTEM_PROMPT,
    get_match_preview_prompt,
    get_live_goal_prompt,
    get_fulltime_recap_prompt,
    get_transfer_alert_prompt,
    get_fan_banter_prompt,
    get_match_importance_eval_prompt,
    get_injury_alert_prompt,
    get_breaking_news_prompt
)
from src.agent.seo_optimizer import SocialSEOOptimizer

VIP_CLUBS = {
    "real madrid", "barcelona", "manchester city", "man city", "arsenal",
    "liverpool", "manchester united", "man utd", "chelsea", "tottenham",
    "spurs", "paris saint-germain", "psg", "bayern munich", "bayern",
    "borussia dortmund", "dortmund", "juventus", "inter milan", "inter",
    "ac milan", "milan", "atletico madrid", "al nassr", "al hilal", "inter miami"
}

VIP_PLAYERS = {
    "messi", "ronaldo", "cristiano", "mbappe", "neymar", "haaland",
    "bellingham", "vinicius", "vini", "rodri", "de bruyne", "salah",
    "lamine yamal", "yamal", "harry kane", "kane", "saka", "palmer",
    "musiala", "wirtz", "lewandowski"
}

class FootballAIAgent:
    """
    AI Agent that creates platform-tailored football content for X and Instagram.
    Uses Google Gemini with automatic fallback to high-engagement heuristics.
    """

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = os.getenv("GEMINI_API_KEY") if api_key is None else api_key
        self.model_name = model_name or os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
        self.client = None
        
        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[AIAgent] Warning initializing Gemini client: {type(e).__name__}")

    def evaluate_match_importance(self, match: Match) -> Dict[str, Any]:
        """
        Evaluates whether a match is worthy of an Instagram feed post / priority Twitter spotlight.
        Uses exact entity + Tier-1 league matching via SocialSEOOptimizer.
        """
        return SocialSEOOptimizer.evaluate_fixture_vip(
            match.home_team.name,
            match.away_team.name,
            match.league.name,
            match.league.country or ""
        )

    def _finalize_seo(self, post: SocialPost, context_hint: str = "") -> SocialPost:
        """Applies X & Instagram SEO optimization rules across every post type."""
        post.content_x = SocialSEOOptimizer.optimize_tweet(
            post.content_x,
            context_hint=context_hint,
            post_type=post.post_type
        )
        post.content_instagram = SocialSEOOptimizer.optimize_instagram_caption(
            post.content_instagram,
            context_hint=context_hint
        )
        return post

    def generate_match_preview(self, match: Match) -> SocialPost:
        """Create pre-match preview post."""
        match_data = {
            "league": match.league.name,
            "round": match.league.round or "Matchday",
            "home_team": match.home_team.name,
            "away_team": match.away_team.name,
            "venue": match.venue.name or "Main Stadium"
        }

        prompt = get_match_preview_prompt(match_data)
        data = self._call_gemini(prompt)

        if not data:
            data = {
                "headline": f"MATCHDAY: {match.home_team.name} vs {match.away_team.name}",
                "content_x": f"⚔️ MATCHDAY! {match.home_team.name} host {match.away_team.name} at {match.venue.name} in a massive {match.league.name} clash!\n\nWho takes the 3 points today? Drop your score predictions! 👇\n\n#{match.home_team.code or 'Football'} #{match.away_team.code or 'Matchday'}",
                "content_instagram": (
                    f"IT'S MATCHDAY! 🔴⚡\n\n"
                    f"{match.home_team.name} and {match.away_team.name} face off today in a high-stakes {match.league.name} showdown at {match.venue.name}.\n\n"
                    f"Both sides are desperate for maximum points as the race heats up. Can the hosts dominate at home, or will the visitors pull off a statement victory on enemy turf?\n\n"
                    f"💬 Let us know your final score predictions and key player to watch in the comments below!\n\n"
                    f"#Football #Matchday #{match.league.name.replace(' ', '')} #{match.home_team.name.replace(' ', '')} #{match.away_team.name.replace(' ', '')} #Soccer #GameDay"
                ),
                "hashtags": ["Football", "Matchday", match.league.name.replace(" ", "")]
            }

        importance = self.evaluate_match_importance(match)
        post = SocialPost(
            post_type="PREVIEW",
            headline=data.get("headline", f"{match.home_team.name} vs {match.away_team.name}"),
            content_x=data.get("content_x", ""),
            content_instagram=data.get("content_instagram", ""),
            hashtags=data.get("hashtags", []),
            importance_score=importance["importance_score"],
            is_vip=importance["is_vip"],
            metadata={"fixture_id": match.fixture_id, "importance_reason": importance["reason"]}
        )
        return self._finalize_seo(post, f"{match.home_team.name} {match.away_team.name} {match.league.name}")

    def generate_live_goal(self, match: Match, event: MatchEvent) -> SocialPost:
        """Create real-time goal alert post."""
        match_data = {
            "league": match.league.name,
            "home_team": match.home_team.name,
            "away_team": match.away_team.name,
            "score_home": match.goals.home,
            "score_away": match.goals.away
        }
        event_data = {
            "player_name": event.player_name,
            "team_name": event.team_name,
            "minute": event.time_elapsed,
            "assist_name": event.assist_name
        }

        prompt = get_live_goal_prompt(match_data, event_data)
        data = self._call_gemini(prompt)

        if not data:
            assist_text = f" (Assist: {event.assist_name})" if event.assist_name else ""
            data = {
                "headline": f"GOAL! {event.player_name} ({event.time_elapsed}')",
                "content_x": f"🚨 GOAL! {event.player_name} strikes in the {event.time_elapsed}' minute!{assist_text}\n\n{match.home_team.name} {match.goals.home} - {match.goals.away} {match.away_team.name}\n\nPure drama in {match.league.name}! 🔥",
                "content_instagram": (
                    f"GOAAAL! ⚽🔥\n\n"
                    f"{event.player_name} finds the back of the net in the {event.time_elapsed}th minute for {event.team_name}! {assist_text}\n\n"
                    f"Current Score:\n"
                    f"{match.home_team.name} {match.goals.home} - {match.goals.away} {match.away_team.name}\n\n"
                    f"Are we looking at the match-winning moment? React with an emoji below! 👇\n\n"
                    f"#Goal #LiveScore #{match.league.name.replace(' ', '')} #{event.team_name.replace(' ', '')} #Football"
                ),
                "hashtags": ["Goal", "LiveScore", event.team_name.replace(" ", "")]
            }

        is_vip_player = any(p in event.player_name.lower() for p in VIP_PLAYERS)
        is_vip_team = any(c in event.team_name.lower() for c in VIP_CLUBS)
        is_vip = is_vip_player or is_vip_team

        post = SocialPost(
            post_type="GOAL",
            headline=data.get("headline", f"GOAL: {event.player_name}"),
            content_x=data.get("content_x", ""),
            content_instagram=data.get("content_instagram", ""),
            hashtags=data.get("hashtags", []),
            importance_score=9 if is_vip else 6,
            is_vip=is_vip,
            metadata={"fixture_id": match.fixture_id, "event_key": event.event_key}
        )
        return self._finalize_seo(post, f"{event.player_name} {event.team_name} {match.league.name}")

    def generate_fulltime_recap(self, match: Match) -> SocialPost:
        """Create full-time match recap post."""
        events_list = [
            {"player_name": e.player_name, "minute": e.time_elapsed, "type": e.type}
            for e in match.events
        ]
        match_data = {
            "league": match.league.name,
            "home_team": match.home_team.name,
            "away_team": match.away_team.name,
            "score_home": match.goals.home,
            "score_away": match.goals.away,
            "venue": match.venue.name,
            "events": events_list
        }

        prompt = get_fulltime_recap_prompt(match_data)
        data = self._call_gemini(prompt)

        used_ai = bool(data)
        if not data:
            home, away = match.home_team.name, match.away_team.name
            h, a = match.goals.home, match.goals.away
            score = f"{home} {h}-{a} {away}"
            result = "All square" if h == a else f"{home if h > a else away} win"
            data = {
                "headline": score,
                "content_x": f"FT | {score}\n{match.league.name} at {match.venue.name}.",
                "content_instagram": f"{result} at {match.venue.name}.\n\n{score}\n{match.league.name} | Full time\n\nWho was your player of the match?",
            }
        importance = self.evaluate_match_importance(match)
        post = SocialPost(post_type="FULLTIME", headline=data["headline"],
                          content_x=data["content_x"], content_instagram=data["content_instagram"],
                          importance_score=importance["importance_score"], is_vip=importance["is_vip"],
                          metadata={"ai": used_ai, "fixture_id": match.fixture_id})
        return self._finalize_seo(post, f"{match.home_team.name} {match.away_team.name} {match.league.name}")

    def generate_transfer_alert(self, transfer: TransferNews) -> SocialPost:
        """Create breaking transfer news post."""
        transfer_dict = transfer.model_dump()
        prompt = get_transfer_alert_prompt(transfer_dict)
        data = self._call_gemini(prompt)

        if not data:
            badge = "🚨 HERE WE GO!" if "here we go" in transfer.tier.lower() else "🚨 BREAKING:"
            data = {
                "headline": f"{badge} {transfer.player_name} to {transfer.target_club}",
                "content_x": f"{badge} {transfer.player_name} has agreed terms to join {transfer.target_club} from {transfer.current_club}! Fee reported around {transfer.fee_estimate}.\n\nSource: {transfer.source}.\n\nRate this transfer from 1-10! 👇 #TransferNews",
                "content_instagram": (
                    f"{badge} DEAL AGREED! 🤝✈️\n\n"
                    f"{transfer.player_name} is set to sign for {transfer.target_club} from {transfer.current_club}!\n\n"
                    f"📌 Transfer Details:\n"
                    f"• Type: {transfer.transfer_type}\n"
                    f"• Fee: {transfer.fee_estimate}\n"
                    f"• Reliability: {transfer.tier} ({transfer.source})\n\n"
                    f"{transfer.details}\n\n"
                    f"A massive move for {transfer.target_club}. How does he fit into their starting XI? Drop your thoughts below! 👇\n\n"
                    f"#Transfers #TransferWindow #HereWeGo #{transfer.target_club.replace(' ', '')} #{transfer.current_club.replace(' ', '')} #Football"
                ),
                "hashtags": ["Transfers", "TransferWindow", "HereWeGo", transfer.target_club.replace(" ", "")]
            }

        is_vip = any(p in transfer.player_name.lower() for p in VIP_PLAYERS) or any(c in transfer.target_club.lower() or c in transfer.current_club.lower() for c in VIP_CLUBS)

        post = SocialPost(
            post_type="TRANSFER",
            headline=data.get("headline", f"Transfer: {transfer.player_name}"),
            content_x=data.get("content_x", ""),
            content_instagram=data.get("content_instagram", ""),
            hashtags=data.get("hashtags", []),
            importance_score=10 if is_vip else 7,
            is_vip=is_vip,
            metadata={"player": transfer.player_name}
        )
        return self._finalize_seo(post, f"{transfer.player_name} {transfer.target_club} {transfer.current_club}")

    def generate_injury_alert(self, injury: InjuryNews) -> SocialPost:
        """Create breaking injury alert post."""
        injury_data = {
            "player_name": injury.player_name,
            "club": injury.club,
            "injury_type": injury.injury_type,
            "severity": injury.severity,
            "expected_out": injury.expected_out,
            "missed_fixtures": injury.missed_fixtures,
            "details": injury.details
        }
        prompt = get_injury_alert_prompt(injury_data)
        data = self._call_gemini(prompt)

        if not data:
            data = {
                "headline": f"INJURY BLOW: {injury.player_name} Sidelined",
                "content_x": f"🚨 INJURY ALERT: {injury.player_name} has suffered a {injury.injury_type} and is expected to be out for {injury.expected_out} for {injury.club}.\n\nMassive blow for their upcoming fixtures! 🤕⚽",
                "content_instagram": (
                    f"MASSIVE INJURY BLOW! 🚨🏥\n\n"
                    f"{injury.club} have confirmed that {injury.player_name} has suffered a {injury.injury_type} and is expected to be sidelined for {injury.expected_out}.\n\n"
                    f"This comes at a crucial phase in their season with key matches on the horizon. How will {injury.club} manage without one of their key performers?\n\n"
                    f"💬 Send your recovery messages to {injury.player_name} below! 👇\n\n"
                    f"#InjuryAlert #{injury.club.replace(' ', '')} #{injury.player_name.replace(' ', '')} #FootballNews #Soccer #PremierLeague"
                ),
                "hashtags": ["InjuryAlert", injury.club.replace(" ", ""), injury.player_name.replace(" ", ""), "FootballNews"]
            }

        is_vip = any(p in injury.player_name.lower() for p in VIP_PLAYERS) or any(c in injury.club.lower() for c in VIP_CLUBS)

        post = SocialPost(
            post_type="INJURY",
            headline=data.get("headline", f"INJURY: {injury.player_name}"),
            content_x=data.get("content_x", ""),
            content_instagram=data.get("content_instagram", ""),
            hashtags=data.get("hashtags", []),
            importance_score=9 if is_vip else 7,
            is_vip=is_vip,
            metadata={"player": injury.player_name, "club": injury.club}
        )
        return self._finalize_seo(post, f"{injury.player_name} {injury.club}")

    def generate_fan_debate(self, topic: str) -> SocialPost:
        """Create high-engagement football debate post."""
        prompt = get_fan_banter_prompt(topic)
        data = self._call_gemini(prompt)

        if not data:
            data = {
                "headline": f"DEBATE: {topic}",
                "content_x": f"🔥 BIG FOOTBALL DEBATE:\n\n{topic}\n\nThere is only one right answer. Reply with your choice and defend it! 👇⚽",
                "content_instagram": (
                    f"LET'S SETTLE THIS DEBATE ONCE AND FOR ALL! 🗣️🔥\n\n"
                    f"{topic}\n\n"
                    f"Football fans have argued about this for years. What's your verdict? Give your honest ranking in the comments! 👇\n\n"
                    f"#FootballDebate #Soccer #FootballCommunity #GOAT #FootballFans"
                ),
                "hashtags": ["FootballDebate", "Soccer", "FootballFans"]
            }

        post = SocialPost(
            post_type="BANTER",
            headline=data.get("headline", topic),
            content_x=data.get("content_x", ""),
            content_instagram=data.get("content_instagram", ""),
            hashtags=data.get("hashtags", []),
            metadata={"topic": topic}
        )
        return self._finalize_seo(post, topic)

    def generate_breaking_news_post(self, news_item: Any) -> SocialPost:
        """Create SEO-optimized breaking news, transfer, or injury post from live football RSS."""
        news_dict = {
            "category": news_item.category,
            "source": news_item.source,
            "title": news_item.title,
            "summary": news_item.summary,
            "entities": news_item.entities
        }
        prompt = get_breaking_news_prompt(news_dict)
        data = self._call_gemini(prompt)

        if not data:
            prefix = "🚨 BREAKING:" if news_item.category == "BREAKING" else (
                "🚨 TRANSFER INTEL:" if news_item.category == "TRANSFER" else (
                    "🏥 INJURY UPDATE:" if news_item.category == "INJURY" else "⚡ FOOTBALL NEWS:"
                )
            )
            data = {
                "headline": news_item.title[:80],
                "content_x": f"{prefix} {news_item.title}\n\n(via {news_item.source})\n\nThoughts? 👇",
                "content_instagram": (
                    f"{prefix} {news_item.title}\n\n"
                    f"{news_item.summary}\n\n"
                    f"Source: {news_item.source}\n\n"
                    f"💬 What's your reaction to this latest football news? Sound off below! 👇"
                ),
                "hashtags": [t.lstrip("#") for t in (news_item.suggested_tags or ["FootballNews", "Football"])]
            }

        post_type = news_item.category if news_item.category in ("TRANSFER", "INJURY") else "BREAKING"
        post = SocialPost(
            post_type=post_type,
            headline=data.get("headline", news_item.title),
            content_x=data.get("content_x", ""),
            content_instagram=data.get("content_instagram", ""),
            hashtags=data.get("hashtags", []),
            importance_score=news_item.seo_score,
            is_vip=news_item.is_vip,
            metadata={"news_id": news_item.news_id, "source": news_item.source, "url": news_item.url}
        )
        return self._finalize_seo(post, f"{news_item.title} {' '.join(news_item.entities)}")

    def _call_gemini(self, prompt: str) -> Optional[Dict[str, Any]]:
        """Invokes Gemini LLM and parses JSON output safely."""
        if not self.client:
            return None

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={
                    "system_instruction": FOOTBALL_SYSTEM_PROMPT,
                    "response_mime_type": "application/json"
                }
            )
            raw_text = response.text.strip()
            # Clean possible markdown wrapping if returned
            if raw_text.startswith("```json"):
                raw_text = raw_text[7:]
            if raw_text.startswith("```"):
                raw_text = raw_text[3:]
            if raw_text.endswith("```"):
                raw_text = raw_text[:-3]
            data = json.loads(raw_text.strip())
            if not isinstance(data, dict):
                return None
            if any(not isinstance(data.get(k), str) or not data[k].strip()
                   for k in ("headline", "content_x", "content_instagram")):
                return None
            if not isinstance(data.get("hashtags", []), list) or any(
                not isinstance(tag, str) for tag in data.get("hashtags", [])
            ):
                return None
            return data
        except Exception as e:
            print(f"[AIAgent] Gemini generation failed: {type(e).__name__}. Falling back to default format.")
            return None
