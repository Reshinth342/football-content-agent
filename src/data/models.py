from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class Team(BaseModel):
    id: int
    name: str
    logo: str = ""
    code: Optional[str] = None

class League(BaseModel):
    id: int
    name: str
    country: str = ""
    logo: str = ""
    round: Optional[str] = None
    season: Optional[int] = None

class Venue(BaseModel):
    id: Optional[int] = None
    name: str = ""
    city: str = ""

class MatchStatus(BaseModel):
    long: str = "Not Started"
    short: str = "NS"   # NS, 1H, HT, 2H, ET, P, FT, AET, PEN, PST, CANC
    elapsed: Optional[int] = None

class Goals(BaseModel):
    home: Optional[int] = 0
    away: Optional[int] = 0

class MatchEvent(BaseModel):
    time_elapsed: int
    time_extra: Optional[int] = None
    team_name: str
    player_name: str
    assist_name: Optional[str] = None
    type: str           # "Goal", "Card", "subst", "Var"
    detail: str         # "Normal Goal", "Own Goal", "Penalty", "Yellow Card", "Red Card"
    comments: Optional[str] = None

    @property
    def event_key(self) -> str:
        """Unique identifier for deduplication."""
        return f"{self.type}_{self.detail}_{self.time_elapsed}_{self.player_name}"

class Match(BaseModel):
    fixture_id: int
    league: League
    home_team: Team
    away_team: Team
    status: MatchStatus
    goals: Goals
    venue: Venue
    events: List[MatchEvent] = Field(default_factory=list)
    stats: Dict[str, Any] = Field(default_factory=dict)
    timestamp: int = 0

    @property
    def is_live(self) -> bool:
        return self.status.short in ["1H", "HT", "2H", "ET", "P", "LIVE"]

    @property
    def is_finished(self) -> bool:
        return self.status.short in ["FT", "AET", "PEN"]

    @property
    def is_upcoming(self) -> bool:
        return self.status.short == "NS"

class TransferNews(BaseModel):
    player_name: str
    position: str = "Forward"
    current_club: str
    target_club: str
    transfer_type: str = "Permanent"  # "Permanent", "Loan", "Free"
    fee_estimate: Optional[str] = None
    tier: str = "Tier 1"             # "Tier 1", "Tier 2", "Official", "Here We Go"
    source: str = "Fabrizio Romano"
    details: str = ""

class InjuryNews(BaseModel):
    player_name: str
    club: str
    injury_type: str               # e.g. "ACL Tear", "Hamstring Strain", "Ankle Sprain"
    severity: str = "High"         # "High", "Critical", "Moderate"
    expected_out: str              # e.g. "3-4 Weeks", "6 Months", "Season Over"
    missed_fixtures: Optional[str] = None
    source: str = "Club Medical / The Athletic"
    details: str = ""

class BreakingNews(BaseModel):
    headline: str
    category: str                  # "MANAGER", "TROPHY", "RECORD", "SCANDAL"
    entity: str                    # Club or Player involved
    details: str
    tier: str = "Official"

class SocialPost(BaseModel):
    post_type: str  # "PREVIEW", "GOAL", "RED_CARD", "HALFTIME", "FULLTIME", "TRANSFER", "INJURY", "BREAKING", "BANTER"
    headline: str
    content_x: str
    content_instagram: str
    hashtags: List[str] = Field(default_factory=list)
    media_path: Optional[str] = None
    importance_score: int = 5     # 1-10 viral / importance score
    is_vip: bool = False          # True if involves Real Madrid, Man City, Messi, Ronaldo, Mbappe, etc.
    metadata: Dict[str, Any] = Field(default_factory=dict)
