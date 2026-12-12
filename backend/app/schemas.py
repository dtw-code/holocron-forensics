"""Frozen response contract. Owned by P1. Read-only for P2 and P3.

Every model here is permissive on extra keys (additive fields never break a
consumer) but strict on the keys named: P2's analytics output must contain all
of them, and P3 transcribes these shapes into TypeScript.
"""
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class Base(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)


# ------------------------------------------------------- normalised submission

class Submission(Base):
    id: int
    handle: str
    createdAt: int
    relativeTimeSeconds: Optional[int] = None
    inContest: bool
    contestId: Optional[int] = None
    problemIndex: Optional[str] = None
    problemKey: str
    problemName: str
    problemRating: Optional[int] = None
    tags: List[str] = Field(default_factory=list)
    participantType: Optional[str] = None
    language: Optional[str] = None
    verdict: Optional[str] = None
    passedTestCount: int = 0
    timeConsumedMillis: int = 0
    memoryConsumedBytes: int = 0


# -------------------------------------------------------------- attempt chain

class AttemptChain(Base):
    key: str
    problemKey: str
    problemName: str
    problemRating: Optional[int] = None
    tags: List[str] = Field(default_factory=list)
    contestId: Optional[int] = None
    problemIndex: Optional[str] = None
    participantType: Optional[str] = None
    inContest: bool
    attempts: List[Submission] = Field(default_factory=list)
    attemptCount: int
    solved: bool
    attemptsToSolve: Optional[int] = None
    wastedSubmissions: int
    verdictSequence: List[str] = Field(default_factory=list)
    firstAttemptAt: int
    solvedAt: Optional[int] = None
    timeToSolveSeconds: Optional[int] = None
    firstAttemptRelativeSeconds: Optional[int] = None
    solveOrderInContest: Optional[int] = None
    abandoned: bool
    mistakeTags: List[str] = Field(default_factory=list)


# ------------------------------------------------------------------ envelopes

class Envelope(Base):
    handle: str
    generatedAt: int


class Health(Base):
    ok: bool = True


class IngestRequest(Base):
    handle: str
    force: bool = False


class IngestResponse(Base):
    handle: str
    submissionCount: int
    contestCount: int
    ratingPoints: int
    cachedAt: int


# -------------------------------------------------------------------- profile

class RatingPoint(Base):
    contestId: int
    contestName: str
    rank: int
    ratingUpdateTimeSeconds: int
    oldRating: int
    newRating: int


class Profile(Envelope):
    handle: str
    rank: Optional[str] = None
    rating: Optional[int] = None
    maxRating: Optional[int] = None
    maxRank: Optional[str] = None
    avatar: Optional[str] = None
    country: Optional[str] = None
    organization: Optional[str] = None
    registeredAt: Optional[int] = None
    ratingHistory: List[RatingPoint] = Field(default_factory=list)
    totalSubmissions: int = 0
    problemsAttempted: int = 0
    problemsSolved: int = 0
    wastedSubmissions: int = 0
    overallAccuracy: float = 0.0
    firstAttemptAccuracy: float = 0.0
    contestCount: int = 0


# ------------------------------------------------------------ mistake profile

class MistakeExample(Base):
    problemKey: str
    problemName: str
    problemRating: Optional[int] = None
    contestId: Optional[int] = None
    verdictSequence: List[str] = Field(default_factory=list)
    attemptCount: int
    url: Optional[str] = None


class MistakeRow(Base):
    tag: str
    label: str
    count: int
    share: float
    severity: int
    affectedProblems: int
    examples: List[MistakeExample] = Field(default_factory=list)


class MistakeProfile(Envelope):
    totalChains: int = 0
    totalMistakes: int = 0
    mistakes: List[MistakeRow] = Field(default_factory=list)


class ChainsResponse(Envelope):
    chains: List[AttemptChain] = Field(default_factory=list)


# ---------------------------------------------------------------- code review

class CodeReviewRequest(Base):
    source: str
    language: Optional[str] = None


class CodeReviewFinding(Base):
    rule: str
    label: str
    severity: str
    line: int
    snippet: str
    explanation: str
    relatedTag: Optional[str] = None


class CodeReviewResponse(Base):
    language: Optional[str] = None
    findings: List[CodeReviewFinding] = Field(default_factory=list)


# ------------------------------------------------------- P2: recurring errors

class RecurringCluster(Base):
    tag: str
    label: str
    topic: str
    occurrences: int
    affectedProblems: int
    wastedSubmissions: int
    severity: int
    score: float
    trend: str
    firstSeen: int
    lastSeen: int
    exampleProblemKeys: List[str] = Field(default_factory=list)


class RecurringResponse(Envelope):
    clusters: List[RecurringCluster] = Field(default_factory=list)


# ------------------------------------------------------ P2: contest behaviour

class ContestRow(Base):
    contestId: int
    contestName: str
    startedAt: int
    ratingBefore: Optional[int] = None
    ratingAfter: Optional[int] = None
    ratingDelta: Optional[int] = None
    rank: Optional[int] = None
    problemsAttempted: int
    problemsSolved: int
    wastedSubmissions: int
    abandonedCount: int
    solveOrder: List[str] = Field(default_factory=list)
    expectedOrder: List[str] = Field(default_factory=list)
    outOfOrder: bool = False
    minutesPerProblem: Dict[str, float] = Field(default_factory=dict)
    mistakeTags: List[str] = Field(default_factory=list)


class ContestsResponse(Envelope):
    contests: List[ContestRow] = Field(default_factory=list)


# ----------------------------------------------------------- P2: difficulty

class DifficultyBand(Base):
    band: str
    low: Optional[int] = None
    high: Optional[int] = None
    attempted: int
    solved: int
    successRate: float
    firstAttemptAccuracy: float
    avgAttemptsToSolve: float
    avgMinutesToSolve: float
    mistakeMix: Dict[str, int] = Field(default_factory=dict)
    cliff: bool = False


class DifficultyResponse(Envelope):
    userRating: Optional[int] = None
    bands: List[DifficultyBand] = Field(default_factory=list)
    cliffBand: Optional[str] = None


# -------------------------------------------------------- P2: time pressure

class TimeBucket(Base):
    bucket: str
    label: str
    submissions: int
    firstAttemptAccuracy: float
    wastedShare: float
    topMistakeTag: Optional[str] = None


class TimePressureResponse(Envelope):
    buckets: List[TimeBucket] = Field(default_factory=list)
    rushPenalty: float = 0.0
    verdict: str = ""


# --------------------------------------------------------- P2: longitudinal

class LongitudinalWindow(Base):
    periodStart: int
    label: str
    contests: int
    ratingDelta: int
    firstAttemptAccuracy: float
    wastedPerContest: float
    tagCounts: Dict[str, int] = Field(default_factory=dict)


class LongitudinalResponse(Envelope):
    windows: List[LongitudinalWindow] = Field(default_factory=list)
    consistencyScore: float = 0.0
    improving: List[str] = Field(default_factory=list)
    persistent: List[str] = Field(default_factory=list)


# ---------------------------------------------------------------- P2: report

class Evidence(Base):
    problemKey: str
    problemName: str
    verdictSequence: List[str] = Field(default_factory=list)
    url: str


class Finding(Base):
    id: str
    title: str
    severity: str
    confidence: float
    statistic: str
    evidence: List[Evidence] = Field(default_factory=list)
    objective: str
    relatedTags: List[str] = Field(default_factory=list)


class ReportResponse(Envelope):
    headline: str = ""
    findings: List[Finding] = Field(default_factory=list)
