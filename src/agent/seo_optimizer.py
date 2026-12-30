import re
from typing import List, Tuple, Dict, Any

# Canonical high-volume X/Twitter & Instagram entity hashtags
CLUB_HASHTAGS: Dict[str, str] = {
    "manchester united": "#MUFC",
    "man united": "#MUFC",
    "man utd": "#MUFC",
    "liverpool": "#LFC",
    "arsenal": "#Arsenal",
    "manchester city": "#ManCity",
    "man city": "#ManCity",
    "chelsea": "#CFC",
    "tottenham": "#THFC",
    "spurs": "#THFC",
    "newcastle": "#NUFC",
    "aston villa": "#AVFC",
    "real madrid": "#RealMadrid",
    "barcelona": "#FCBarcelona",
    "barca": "#FCBarcelona",
    "atletico madrid": "#Atleti",
    "bayern munich": "#FCBayern",
    "bayern": "#FCBayern",
    "borussia dortmund": "#BVB",
    "dortmund": "#BVB",
    "paris saint-germain": "#PSG",
    "psg": "#PSG",
    "juventus": "#Juventus",
    "inter milan": "#Inter",
    "ac milan": "#ACMilan",
    "napoli": "#Napoli",
    "inter miami": "#InterMiami",
    "al nassr": "#AlNassr",
}

COMPETITION_HASHTAGS: Dict[str, str] = {
    "champions league": "#UCL",
    "ucl": "#UCL",
    "premier league": "#PremierLeague",
    "la liga": "#LaLiga",
    "serie a": "#SerieA",
    "bundesliga": "#Bundesliga",
    "ligue 1": "#Ligue1",
    "europa league": "#UEL",
    "fa cup": "#FACup",
    "world cup": "#WorldCup",
    "euro": "#EURO",
    "copa america": "#CopaAmerica",
    "ballon d'or": "#BallondOr",
}

STAR_PLAYERS: Dict[str, str] = {
    "messi": "#Messi",
    "lionel messi": "#Messi",
    "ronaldo": "#CR7",
    "cristiano ronaldo": "#CR7",
    "mbappe": "#Mbappe",
    "kylian mbappe": "#Mbappe",
    "mbappé": "#Mbappe",
    "haaland": "#Haaland",
    "erling haaland": "#Haaland",
    "bellingham": "#Bellingham",
    "jude bellingham": "#Bellingham",
    "vinicius": "#ViniJr",
    "vini jr": "#ViniJr",
    "yamal": "#LamineYamal",
    "lamine yamal": "#LamineYamal",
    "salah": "#Salah",
    "mo salah": "#Salah",
    "mohamed salah": "#Salah",
    "palmer": "#ColePalmer",
    "saka": "#Saka",
    "harry kane": "#HarryKane",
    "neymar": "#Neymar",
    "rodri": "#Rodri",
    "wirtz": "#Wirtz",
    "de bruyne": "#DeBruyne",
    "pedri": "#Pedri",
    "lewandowski": "#Lewandowski",
    "arteta": "#Arsenal",
    "guardiola": "#ManCity",
    "slot": "#LFC",
    "amorim": "#MUFC",
    "ancelotti": "#RealMadrid",
    "flick": "#FCBarcelona",
}

HIGH_INTENT_KEYWORDS = [
    "breaking", "official", "confirmed", "here we go", "transfer", "deal",
    "injury", "ruled out", "suspended", "sacked", "appointed", "contract",
    "record", "goal", "win", "defeat", "derby", "clash", "lineup", "update"
]

REPLY_CTAS = [
    "Thoughts? 👇",
    "Agree or disagree? 👇",
    "W or L? Drop your take! 👇",
    "Rate this 1-10 below! 👇",
    "Who wins this? 👇",
]


class SocialSEOOptimizer:
    """
    Optimizes posts for X (Twitter) and Instagram Search + Feed Ranking Algorithms:
    - X Algorithm: Front-loaded search entities, max 2 high-volume hashtags (avoids spam penalty),
      punchy readability, visual card pairing, and reply-driving CTAs (replies weight ~27x likes).
    - Instagram SEO: Descriptive keyword-rich opening line + focused 6-8 niche hashtags.
    """

    @staticmethod
    def extract_entities(text: str) -> Tuple[List[str], List[str], int]:
        """
        Extracts canonical hashtags and matched VIP entities from raw text.
        Returns: (canonical_hashtags, matched_entities, seo_score_1_to_10)
        """
        lower = f" {text.lower()} "
        tags: List[str] = []
        entities: List[str] = []
        score = 5

        for club, tag in CLUB_HASHTAGS.items():
            if re.search(rf"\b{re.escape(club)}\b", lower):
                entities.append(club.title())
                if tag not in tags:
                    tags.append(tag)
                score += 2

        for player, tag in STAR_PLAYERS.items():
            if re.search(rf"\b{re.escape(player)}\b", lower):
                entities.append(player.title())
                if tag not in tags:
                    tags.append(tag)
                score += 2

        for comp, tag in COMPETITION_HASHTAGS.items():
            if re.search(rf"\b{re.escape(comp)}\b", lower):
                entities.append(comp.title())
                if tag not in tags:
                    tags.append(tag)
                score += 1

        if any(kw in lower for kw in ["transfer", "here we go", "sign", "bid", "offer", "contract"]):
            score += 1
            if "#TransferNews" not in tags:
                tags.append("#TransferNews")

        if any(kw in lower for kw in ["injury", "ruled out", "sidelined", "surgery", "scan"]):
            score += 1

        if any(kw in lower for kw in ["breaking", "official", "confirmed", "sacked"]):
            score += 1

        return tags, list(dict.fromkeys(entities)), min(10, max(1, score))

    @classmethod
    def optimize_tweet(cls, text: str, context_hint: str = "", post_type: str = "NEWS") -> str:
        """
        Enforces X SEO & algorithm best practices:
        - Strips excess hashtags (>2 hashtags reduces reach on X).
        - Ensures up to 2 high-volume canonical entity hashtags (#MUFC, #UCL, etc.).
        - Ensures an engagement reply prompt if none is present.
        - Strictly keeps length <= 265 chars without cutting words.
        """
        cleaned = (text or "").strip()
        existing_tags = re.findall(r"#[A-Za-z0-9_]+", cleaned)
        body = re.sub(r"#[A-Za-z0-9_]+", "", cleaned)
        body = re.sub(r"[ \t]+", " ", body)
        body = re.sub(r"\n{3,}", "\n\n", body).strip()

        # Select top 2 canonical hashtags from entity analysis + existing tags
        detected_tags, _, _ = cls.extract_entities(f"{cleaned} {context_hint}")
        chosen_tags: List[str] = []
        for t in detected_tags + existing_tags:
            norm = t if t.startswith("#") else f"#{t}"
            if norm.lower() not in {c.lower() for c in chosen_tags}:
                chosen_tags.append(norm)
            if len(chosen_tags) == 2:
                break

        if not chosen_tags:
            chosen_tags = ["#Football", "#Soccer"]

        # Add a quick reply hook if none exists (boosts X reply velocity)
        has_question_or_cta = ("?" in body) or ("👇" in body)
        if not has_question_or_cta:
            cta = "Who stood out today?" if post_type == "FULLTIME" else REPLY_CTAS[abs(hash(body)) % len(REPLY_CTAS)]
            body = f"{body}\n\n{cta}"

        tags_suffix = " ".join(chosen_tags)
        max_body_len = 265 - len(tags_suffix) - 2

        if len(body) > max_body_len:
            truncated = body[:max_body_len - 3].rsplit(" ", 1)[0].rstrip(".,;:-")
            body = f"{truncated}..."

        return f"{body}\n\n{tags_suffix}".strip()

    @classmethod
    def optimize_instagram_caption(cls, caption: str, context_hint: str = "") -> str:
        """
        Enforces Instagram SEO: preserves clean paragraphs + appends 6-8 targeted hashtags.
        """
        cleaned = (caption or "").strip()
        existing_tags = re.findall(r"#[A-Za-z0-9_]+", cleaned)
        body = re.sub(r"#[A-Za-z0-9_]+", "", cleaned).strip()

        detected_tags, _, _ = cls.extract_entities(f"{cleaned} {context_hint}")
        base_ig_tags = ["#Football", "#Soccer", "#FootballNews", "#FootyTracker"]

        final_tags: List[str] = []
        for t in detected_tags + existing_tags + base_ig_tags:
            norm = t if t.startswith("#") else f"#{t}"
            if norm.lower() not in {c.lower() for c in final_tags}:
                final_tags.append(norm)
            if len(final_tags) == 8:
                break

        return f"{body}\n\n{' '.join(final_tags)}"

    @classmethod
    def evaluate_fixture_vip(cls, home_name: str, away_name: str, league_name: str, country: str = "") -> Dict[str, Any]:
        """
        Strict VIP club & Tier-1 competition matching (excludes minor regional lookalikes).
        """
        h_low = home_name.lower().strip()
        a_low = away_name.lower().strip()
        l_low = league_name.lower().strip()
        c_low = (country or "").lower().strip()

        # Exclude reserve / youth / women / minor lookalike squads
        minor_markers = [" ii", " b ", " u17", " u18", " u19", " u20", " u21", " u23", "reserves", "jets", "montevideo", "sarandi", "tula", "karima", "women"]
        if any(m in f" {h_low} " or m in f" {a_low} " for m in minor_markers):
            return {"importance_score": 3, "is_vip": False, "reason": "Minor/Reserve fixture"}

        exact_vip_clubs = {
            "manchester united", "man united", "liverpool", "arsenal",
            "manchester city", "man city", "chelsea", "tottenham", "tottenham hotspur",
            "newcastle united", "aston villa", "real madrid", "barcelona", "fc barcelona",
            "atletico madrid", "bayern munich", "fc bayern munich", "borussia dortmund",
            "paris saint-germain", "paris sg", "psg", "juventus", "inter milan", "internazionale",
            "ac milan", "napoli", "inter miami", "al nassr", "al hilal"
        }

        is_vip_home = h_low in exact_vip_clubs
        is_vip_away = a_low in exact_vip_clubs

        # Require top European / World country when country metadata is provided
        top_countries = {"england", "spain", "italy", "germany", "france", "eurocups", "europe", "world", "international", ""}
        if c_low not in top_countries and not (is_vip_home or is_vip_away):
            return {"importance_score": 4, "is_vip": False, "reason": f"Regional league ({country}: {league_name})"}

        # Exclude non-UEFA Champions League & minor divisions
        excluded_league_terms = [
            "afc ", "caf ", "concacaf", "ofc ", "women", "youth", "u19", "u21",
            "2.", "3.", "division", "league two", "league one", "championship", "national league",
            "serie b", "segunda", "2. bundesliga", "ligue 2"
        ]
        if any(ex in l_low for ex in excluded_league_terms):
            return {"importance_score": 4, "is_vip": False, "reason": f"Non-Tier-1 league: {league_name}"}

        tier1_leagues = [
            "uefa champions league", "uefa europa league", "premier league",
            "la liga", "laliga", "serie a", "bundesliga", "ligue 1",
            "fa cup", "efl cup", "carabao cup", "copa del rey", "dfb pokal", "fifa world cup"
        ]
        is_tier1_league = any(lg in l_low for lg in tier1_leagues)

        if (is_vip_home or is_vip_away) and is_tier1_league:
            return {"importance_score": 10, "is_vip": True, "reason": f"Tier-1 VIP match: {home_name} vs {away_name}"}
        if is_vip_home or is_vip_away:
            return {"importance_score": 9, "is_vip": True, "reason": f"VIP club fixture: {home_name} vs {away_name}"}
        if is_tier1_league:
            return {"importance_score": 8, "is_vip": True, "reason": f"Tier-1 league fixture: {league_name}"}

        return {"importance_score": 4, "is_vip": False, "reason": f"Regional fixture: {league_name}"}
