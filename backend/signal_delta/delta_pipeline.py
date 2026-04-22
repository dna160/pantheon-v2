"""
Module: delta_scraper.py + delta_classifier.py + observed_state_injector.py
Zone: 1 (Pre-session — always runs, even with existing genome)
Purpose: Refresh Observed State with new social signals since last scrape.
         NEVER touches genome traits. Observed State only.

Combined into one file for Phase 1 — split into separate files in Phase 2 if needed.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any
import structlog

from backend.genome.parameter_definitions import (
    DeltaSignal,
    DeltaSignalType,
    ObservedState,
    VerbalObservedState,
    ParalinguisticObservedState,
)

logger = structlog.get_logger(__name__)

# ================================================================== #
#  DELTA SCRAPER                                                       #
# ================================================================== #

class DeltaScraper:
    """
    Lightweight scrape of new social posts since last_scrape_timestamp.
    Runs in parallel with genome load — 30–60 seconds max.
    Returns empty list on failure — signal delta is always optional.
    """

    async def scrape_since(
        self,
        prospect_id: str,
        last_scrape_timestamp: datetime | None,
    ) -> dict[str, list[dict]]:
        """
        Returns {linkedin_posts: [...], instagram_posts: [...]}
        Only posts newer than last_scrape_timestamp.
        If last_scrape_timestamp is None, scrapes last 30 days.
        """
        from backend.genome.scrape_pipeline.linkedin_scraper import LinkedInScraper
        from backend.genome.scrape_pipeline.instagram_scraper import InstagramScraper

        since_str = (
            last_scrape_timestamp.isoformat()
            if last_scrape_timestamp
            else "30_days_ago"
        )

        li_scraper = LinkedInScraper()
        ig_scraper = InstagramScraper()

        li_delta, ig_delta = await asyncio.gather(
            li_scraper.scrape_delta(prospect_id, since_str),
            ig_scraper.scrape_delta(prospect_id, since_str),
            return_exceptions=True,
        )

        return {
            "linkedin_posts": (
                li_delta.get("recent_posts", [])
                if not isinstance(li_delta, Exception) else []
            ),
            "instagram_posts": (
                ig_delta.get("recent_posts", [])
                if not isinstance(ig_delta, Exception) else []
            ),
        }


# ================================================================== #
#  DELTA CLASSIFIER                                                    #
# ================================================================== #

class DeltaClassifier:
    """
    Classifies each new social post into a DeltaSignalType.
    Rule-based. No LLM. Runs in <1 second on any device.
    """

    # Keyword sets for classification
    VALIDATION_KEYWORDS = {
        "promoted", "promotion", "award", "winner", "milestone", "achievement",
        "launched", "closing", "closed deal", "new role", "excited to announce",
        "dipromosikan", "penghargaan", "pencapaian", "peluncuran", "peran baru",
        "senang mengumumkan",
    }
    FRICTION_KEYWORDS = {
        "challenging", "difficult", "struggle", "setback", "layoff", "let go",
        "uncertain", "tough", "resign", "quit",
        "sulit", "tantangan", "perjuangan", "mundur", "keluar", "tidak pasti",
    }
    MOMENTUM_KEYWORDS = {
        "new venture", "starting", "building", "excited", "opportunity",
        "future", "vision", "growth", "expanding",
        "usaha baru", "mulai", "membangun", "bersemangat", "peluang",
        "masa depan", "visi", "pertumbuhan", "berkembang",
    }
    CONSOLIDATION_KEYWORDS = {
        "defending", "protecting", "staying", "stable", "cautious",
        "not changing", "same team", "committed to current",
        "bertahan", "melindungi", "tetap", "stabil", "hati-hati",
    }

    def classify(
        self,
        prospect_id: str,
        post: dict[str, Any],
        source: str,
    ) -> DeltaSignal | None:
        """
        Classifies a single post. Returns None for NEUTRAL (no display needed).
        """
        text = (post.get("text", "") + " " + post.get("caption", "")).lower()
        timestamp_str = post.get("timestamp", datetime.now(timezone.utc).isoformat())

        try:
            detected_at = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            detected_at = datetime.now(timezone.utc)

        signal_type, rwi_impact, display_msg = self._classify_text(text, detected_at)

        if signal_type == DeltaSignalType.NEUTRAL:
            return None

        return DeltaSignal(
            prospect_id=prospect_id,
            signal_type=signal_type,
            source=source,
            detected_at=detected_at,
            content_summary=text[:120] + "..." if len(text) > 120 else text,
            rwi_impact=rwi_impact,
            display_message=display_msg,
        )

    def _classify_text(
        self, text: str, detected_at: datetime
    ) -> tuple[DeltaSignalType, int, str]:
        words = set(text.split())
        days_ago = (datetime.now(timezone.utc) - detected_at).days

        validation_hits = len(words & self.VALIDATION_KEYWORDS)
        friction_hits = len(words & self.FRICTION_KEYWORDS)
        momentum_hits = len(words & self.MOMENTUM_KEYWORDS)
        consolidation_hits = len(words & self.CONSOLIDATION_KEYWORDS)

        # Dominance check — highest hit count wins
        scores = {
            DeltaSignalType.VALIDATION_EVENT: validation_hits,
            DeltaSignalType.FRICTION_SIGNAL: friction_hits,
            DeltaSignalType.IDENTITY_MOMENTUM: momentum_hits,
            DeltaSignalType.CONSOLIDATION: consolidation_hits,
        }

        max_type = max(scores, key=scores.__getitem__)
        max_score = scores[max_type]

        if max_score == 0:
            return DeltaSignalType.NEUTRAL, 0, ""

        # RWI impact and display message per type
        if max_type == DeltaSignalType.VALIDATION_EVENT:
            rwi_impact = min(20, max(5, 15 - days_ago))
            msg = f"Validation post {days_ago}d ago → RWI +{rwi_impact}"
        elif max_type == DeltaSignalType.FRICTION_SIGNAL:
            rwi_impact = -min(20, max(5, 15 - days_ago))
            msg = f"Friction signal {days_ago}d ago → RWI {rwi_impact}"
        elif max_type == DeltaSignalType.IDENTITY_MOMENTUM:
            rwi_impact = min(15, max(3, 12 - days_ago))
            msg = f"Identity expansion signal {days_ago}d ago → RWI +{rwi_impact}"
        else:  # CONSOLIDATION
            rwi_impact = -min(10, max(2, 8 - days_ago))
            msg = f"Consolidation signal {days_ago}d ago → RWI {rwi_impact}"

        return max_type, rwi_impact, msg


# ================================================================== #
#  OBSERVED STATE INJECTOR                                             #
# ================================================================== #

class ObservedStateInjector:
    """
    Takes classified delta signals and injects their RWI impact
    into the Observed State before session start.

    CRITICAL: This NEVER writes to the genome. Observed State ONLY.
    Delta signals reset with Observed State at session end.
    """

    def inject(
        self,
        observed_state: ObservedState,
        delta_signals: list[DeltaSignal],
        base_rwi: int,
    ) -> tuple[ObservedState, int]:
        """
        Returns (updated_observed_state, adjusted_rwi_score).
        Adjusts rwi_live in verbal state based on delta signal impacts.
        """
        observed_state.delta_signals = delta_signals

        adjusted_rwi = base_rwi
        for signal in delta_signals:
            adjusted_rwi = max(0, min(100, adjusted_rwi + signal.rwi_impact))

        observed_state.verbal.rwi_live = adjusted_rwi

        logger.info(
            "observed_state_injector.injected",
            delta_count=len(delta_signals),
            base_rwi=base_rwi,
            adjusted_rwi=adjusted_rwi,
        )
        return observed_state, adjusted_rwi


# ================================================================== #
#  FACADE: Run the full delta pipeline                                 #
# ================================================================== #

async def run_signal_delta_pipeline(
    prospect_id: str,
    session_id: str,
    last_scrape_timestamp: datetime | None,
    base_rwi: int,
) -> tuple[list[DeltaSignal], int]:
    """
    Convenience function that runs the full delta pipeline:
    scrape → classify → return (signals, adjusted_rwi).

    Observed State injection happens in session_init.py after this returns.
    Returns ([], base_rwi) on any failure — delta is always optional.
    """
    try:
        scraper = DeltaScraper()
        classifier = DeltaClassifier()

        raw = await scraper.scrape_since(prospect_id, last_scrape_timestamp)

        delta_signals: list[DeltaSignal] = []

        for post in raw.get("linkedin_posts", []):
            sig = classifier.classify(prospect_id, post, "linkedin")
            if sig:
                delta_signals.append(sig)

        for post in raw.get("instagram_posts", []):
            sig = classifier.classify(prospect_id, post, "instagram")
            if sig:
                delta_signals.append(sig)

        # Compute adjusted RWI from signals
        adjusted_rwi = base_rwi
        for sig in delta_signals:
            adjusted_rwi = max(0, min(100, adjusted_rwi + sig.rwi_impact))

        logger.info(
            "signal_delta_pipeline.complete",
            prospect_id=prospect_id,
            signals_found=len(delta_signals),
            base_rwi=base_rwi,
            adjusted_rwi=adjusted_rwi,
        )
        return delta_signals, adjusted_rwi

    except Exception as e:
        logger.error("signal_delta_pipeline.error", error=str(e))
        return [], base_rwi
