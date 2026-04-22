"""
main.py — Pantheon 2.0 FastAPI Backend Entry Point
Zone: API layer (wraps Zone 1 and Zone 3 harness calls)
Zone 2 runs entirely on-device in React Native — no FastAPI routes for live session.

Endpoints:
  POST /session/prepare       Zone 1: genome resolve → cache build → return SessionBundle
  POST /session/close         Zone 3: trigger post-session analysis
  GET  /session/{id}/analysis Zone 3: retrieve mutation candidates + mirror report
  POST /session/{id}/mutation/confirm  Gate-approved mutation write
  GET  /health                Health check
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import structlog
import uuid

from backend.harness.harness_runner import HarnessRunner
from backend.harness.harness_config import load_harness_config
from backend.genome.genome_writer import validate_mutation_gate, apply_confirmed_mutation
from backend.genome.parameter_definitions import MutationCandidate, MutationStrength
from backend.db.genome_repo import GenomeRepo
from backend.db.session_repo import SessionRepo
from backend.session.session_models import SessionRecord, SessionOutcome

logger = structlog.get_logger(__name__)

# ================================================================== #
#  APP LIFECYCLE                                                       #
# ================================================================== #

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("pantheon2.backend.starting")
    config = load_harness_config()
    app.state.harness = HarnessRunner(config)
    app.state.genome_repo = GenomeRepo()
    app.state.session_repo = SessionRepo()
    yield
    logger.info("pantheon2.backend.shutdown")


app = FastAPI(
    title="Pantheon 2.0 Backend",
    version="2.0.0",
    lifespan=lifespan,
)


# ================================================================== #
#  REQUEST / RESPONSE MODELS                                          #
# ================================================================== #

class PrepareSessionRequest(BaseModel):
    prospect_id: str
    practitioner_id: str


class PrepareSessionResponse(BaseModel):
    session_id: str
    genome_confidence: str
    rwi_score: int
    rwi_window: str
    delta_signal_count: int
    psych_requires_acknowledgment: bool
    psych_high_flags: int
    psych_summary: str
    is_fallback_cache: bool


class CloseSessionRequest(BaseModel):
    session_id: str
    prospect_id: str
    practitioner_id: str
    outcome: str  # "close_yes" | "close_no" | "follow_up" | "incomplete"


class ConfirmMutationRequest(BaseModel):
    session_id: str
    prospect_id: str
    practitioner_id: str
    trait_name: str
    suggested_delta: int
    evidence: list[str]
    observation_day_span: int
    context_count: int
    has_cold_context_signal: bool


# ================================================================== #
#  ROUTES                                                             #
# ================================================================== #

@app.get("/health")
async def health():
    return {"status": "ok", "service": "pantheon2-backend"}


@app.post("/session/prepare", response_model=PrepareSessionResponse)
async def prepare_session(req: PrepareSessionRequest):
    """
    Zone 1: Full pre-session pipeline.
    Genome resolve → signal delta → RWI → psych review → cache build.
    Returns everything the mobile app needs to render the PreSessionScreen.
    """
    session_id = str(uuid.uuid4())

    try:
        bundle = await app.state.harness.prepare_session(
            session_id=session_id,
            prospect_id=req.prospect_id,
            practitioner_id=req.practitioner_id,
        )

        # Open session record in DB
        session_record = SessionRecord(
            session_id=session_id,
            practitioner_id=req.practitioner_id,
            prospect_id=req.prospect_id,
            genome_confidence=bundle.genome_bundle.confidence.value,
            rwi_at_start=bundle.rwi.score,
        )
        app.state.session_repo.create_session(session_record)

        return PrepareSessionResponse(
            session_id=session_id,
            genome_confidence=bundle.genome_bundle.confidence.value,
            rwi_score=bundle.rwi.score,
            rwi_window=bundle.rwi.window_status,
            delta_signal_count=len(bundle.genome_bundle.delta_signals),
            psych_requires_acknowledgment=bundle.psych_report.get("requires_acknowledgment", False),
            psych_high_flags=bundle.psych_report.get("high_severity_count", 0),
            psych_summary=bundle.psych_report.get("summary", ""),
            is_fallback_cache=bundle.dialog_cache.get("_is_fallback", False),
        )

    except Exception as e:
        logger.error("api.prepare_session.error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/session/close")
async def close_session(req: CloseSessionRequest):
    """
    Zone 3: Triggered when practitioner ends the session.
    Closes session record, triggers async post-session analysis.
    Analysis results retrieved separately via GET /session/{id}/analysis.
    """
    import asyncio

    try:
        outcome = SessionOutcome(req.outcome)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid outcome: {req.outcome}")

    app.state.session_repo.close_session(req.session_id, outcome)

    # Trigger Zone 3 analysis asynchronously — don't block the response
    asyncio.create_task(
        app.state.harness.analyze_session(
            session_id=req.session_id,
            prospect_id=req.prospect_id,
            practitioner_id=req.practitioner_id,
        )
    )

    return {"status": "session_closed", "session_id": req.session_id}


@app.get("/session/{session_id}/analysis")
async def get_session_analysis(session_id: str):
    """
    Returns Zone 3 analysis results: mutation candidates + mirror report.
    Called by mobile app to render MutationReviewScreen and MirrorReportScreen.
    """
    # Analysis is stored in local cache by harness_runner after completion
    import json
    from pathlib import Path

    cache_path = Path(f"./session_cache/{session_id}_analysis.json")
    if not cache_path.exists():
        return {"status": "pending", "message": "Analysis in progress"}

    with open(cache_path) as f:
        return json.load(f)


@app.post("/session/{session_id}/mutation/confirm")
async def confirm_mutation(session_id: str, req: ConfirmMutationRequest):
    """
    Gate-approved mutation write. Called after practitioner taps 'Confirm' in app.
    Validates gate conditions server-side before any genome write.
    """
    genome = app.state.genome_repo.get_by_prospect_id(req.prospect_id)
    if not genome:
        raise HTTPException(status_code=404, detail="Genome not found")

    candidate = MutationCandidate(
        prospect_id=req.prospect_id,
        trait_name=req.trait_name,
        current_score=getattr(genome, req.trait_name),
        suggested_delta=req.suggested_delta,
        suggested_new_score=max(1, min(100, getattr(genome, req.trait_name) + req.suggested_delta)),
        evidence=req.evidence,
        strength=MutationStrength.MODERATE,
    )

    from backend.genome.parameter_definitions import MutationDecision
    gate_result = validate_mutation_gate(
        candidate=candidate,
        existing_log=[],
        has_cold_context_signal=req.has_cold_context_signal,
        observation_day_span=req.observation_day_span,
        context_count=req.context_count,
    )

    if gate_result != MutationDecision.APPROVED:
        raise HTTPException(
            status_code=422,
            detail=f"Mutation gate rejected: {gate_result.value}. "
                   "Minimum: 3+ observations, 2+ contexts, 21+ day span, 1 cold-context signal.",
        )

    updated_genome, log_entry = apply_confirmed_mutation(
        genome=genome,
        candidate=candidate,
        practitioner_id=req.practitioner_id,
        observation_day_span=req.observation_day_span,
        context_count=req.context_count,
        has_cold_context_signal=req.has_cold_context_signal,
    )

    app.state.genome_repo.upsert_genome(updated_genome)
    app.state.genome_repo.append_mutation_log(log_entry)

    logger.info(
        "api.mutation.confirmed",
        trait=req.trait_name,
        delta=req.suggested_delta,
        practitioner=req.practitioner_id,
    )

    return {
        "status": "mutation_applied",
        "trait": req.trait_name,
        "old_score": candidate.current_score,
        "new_score": candidate.suggested_new_score,
    }
