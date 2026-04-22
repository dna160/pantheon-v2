# FILE_TREE.md — Pantheon 2.0 Project Structure
**Machine-readable reference for Claude Code context management.**  
**Update this file whenever you create, rename, or delete a module.**

---

## BUILD STATUS

| Phase | Modules | Status |
|-------|---------|--------|
| Phase 1: Foundation | db/, genome/, rwi/, harness/ | ⬜ Not started |
| Phase 2: Zone 1 Pipeline | psych_review/, dialog/cache_builder, session/session_init | ⬜ Not started |
| Phase 3: Zone 2 Engine | audio/, classifier/, slm/, bars/, dialog/dialog_selector, display/ | ⬜ Not started |
| Phase 4: Zone 3 Pipeline | session/session_analyzer, practitioner/, mutation_review | ⬜ Not started |
| Phase 5: Mobile App | mobile/ble/, mobile/screens/, mobile/components/ | ⬜ Not started |
| Phase 6: Tests | unit/, integration/, latency/ | ⬜ Not started |

---

## COMPLETE FILE TREE

```
pantheon2/
│
├── CLAUDE.md                          [SEED] Harness instructions for Claude Code
├── PRD_Pantheon_2.0.md                [SEED] Product requirements document
├── FILE_TREE.md                       [SEED] This file
├── harness.config.json                [SEED] LLM provider config
├── .env.example                       [SEED] Environment variable template
│
├── skills/
│   ├── harness-orchestrator/
│   │   ├── SKILL.md                   [SEED] Zone 1/3 orchestration spec
│   │   └── prompts/
│   │       ├── zone1_cache_builder.txt        [TODO Phase 2]
│   │       └── zone3_session_analyzer.txt     [TODO Phase 4]
│   └── adversarial-psychologist/
│       ├── SKILL.md                   [SEED] Psych review agent spec
│       └── prompts/
│           ├── validity_review.txt            [TODO Phase 2]
│           └── ecological_validity_review.txt [TODO Phase 2]
│
├── backend/
│   ├── main.py                        [TODO Phase 1] FastAPI entry point
│   ├── requirements.txt               [TODO Phase 1]
│   │
│   ├── harness/
│   │   ├── __init__.py                [TODO Phase 1]
│   │   ├── harness_runner.py          [TODO Phase 1] Main entry: Zone 1 → 2 → 3
│   │   ├── llm_client.py             [TODO Phase 1] Provider-agnostic LLM client
│   │   ├── harness_config.py         [TODO Phase 1] harness.config.json loader
│   │   └── providers/
│   │       ├── anthropic_provider.py  [TODO Phase 1]
│   │       ├── openai_provider.py     [TODO Phase 1]
│   │       ├── gemini_provider.py     [TODO Phase 1]
│   │       └── lmstudio_provider.py   [TODO Phase 1]
│   │
│   ├── genome/
│   │   ├── __init__.py                [TODO Phase 1]
│   │   ├── genome_resolver.py         [TODO Phase 1] Priority: Supabase → scrape → intake
│   │   ├── genome_builder.py          [TODO Phase 1]
│   │   ├── genome_writer.py           [TODO Phase 1] MUTATION GATE LIVES HERE
│   │   ├── parameter_definitions.py   [TODO Phase 1] All 18 params + derivation
│   │   ├── confidence_scorer.py       [TODO Phase 1] HIGH/MEDIUM/LOW
│   │   └── scrape_pipeline/
│   │       ├── __init__.py            [TODO Phase 1]
│   │       ├── linkedin_scraper.py    [TODO Phase 1]
│   │       ├── instagram_scraper.py   [TODO Phase 1]
│   │       └── signal_extractor.py    [TODO Phase 1]
│   │
│   ├── signal_delta/                  ← NEW: pre-session social refresh
│   │   ├── __init__.py                [TODO Phase 1]
│   │   ├── delta_scraper.py           [TODO Phase 1] Scrape since last_scrape_timestamp only
│   │   ├── delta_classifier.py        [TODO Phase 1] VALIDATION/FRICTION/MOMENTUM/CONSOLIDATION
│   │   └── observed_state_injector.py [TODO Phase 1] Writes delta signals to Observed State only
│   │
│   ├── session/
│   │   ├── __init__.py                [TODO Phase 2]
│   │   ├── session_init.py            [TODO Phase 2] Pre-session setup + GO screen
│   │   ├── session_runner.py          [TODO Phase 3] Zone 2 event loop (CRITICAL PATH)
│   │   ├── session_logger.py          [TODO Phase 3] 30s snapshots + events
│   │   └── session_analyzer.py        [TODO Phase 4] Zone 3 log analysis
│   │
│   ├── audio/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   ├── audio_bridge.py            [TODO Phase 3] BLE from Plaud Note Pro
│   │   ├── audio_buffer.py            [TODO Phase 3] 50ms chunks, feeds both streams
│   │   ├── transcription_engine.py    [TODO Phase 3] Stream A: Whisper small → transcript
│   │   ├── audio_signal_processor.py  [TODO Phase 3] Stream B: raw audio → feature vectors
│   │   └── paralinguistic_extractor.py [TODO Phase 3] speech_rate/volume/pause/tension/cadence
│   │
│   ├── classifier/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   ├── moment_classifier.py       [TODO Phase 3] Dispatcher (verbal stream)
│   │   ├── local_classifier.py        [TODO Phase 3] Pre-trained classifier
│   │   ├── slm_classifier.py          [TODO Phase 3] SLM moment classification
│   │   └── divergence_detector.py     [TODO Phase 3] Verbal vs. paralinguistic mismatch → Alert
│   │
│   ├── slm/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   ├── slm_warmer.py              [TODO Phase 3] Pre-load + warm-up
│   │   ├── slm_runner.py              [TODO Phase 3] 350ms timeout runner
│   │   ├── slm_adapter.py             [TODO Phase 3] NEW: live-state adaptation pass on cache options
│   │   └── slm_config.py             [TODO Phase 3] Model path + quantization
│   │
│   ├── rwi/
│   │   ├── __init__.py                [TODO Phase 1]
│   │   └── rwi_calculator.py         [TODO Phase 1]
│   │
│   ├── bars/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   └── bar_calculator.py         [TODO Phase 3] Hook/Close bar engine
│   │
│   ├── dialog/
│   │   ├── __init__.py                [TODO Phase 2]
│   │   ├── cache_builder.py           [TODO Phase 2] Zone 1 LLM → cache (genome foundations)
│   │   ├── dialog_selector.py         [TODO Phase 3] Cache retrieve + SLM adaptation pass
│   │   └── probability_engine.py      [TODO Phase 3] Compression rules + live-state adjustments
│   │
│   ├── display/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   ├── display_driver.py          [TODO Phase 3] Abstract base class
│   │   ├── watch_driver.py            [TODO Phase 3] Bars + 3-word + haptic
│   │   ├── phone_driver.py            [TODO Phase 3] Full HUD
│   │   └── glasses_driver.py          [TODO Phase 3] STUB — logs only
│   │
│   ├── practitioner/
│   │   ├── __init__.py                [TODO Phase 4]
│   │   ├── practitioner_profile.py    [TODO Phase 4] 10 parameters
│   │   ├── practitioner_updater.py    [TODO Phase 4]
│   │   └── mirror_report.py           [TODO Phase 4] 4 observations
│   │
│   ├── psych_review/
│   │   ├── __init__.py                [TODO Phase 2]
│   │   ├── psych_review_agent.py      [TODO Phase 2] Main runner
│   │   ├── validity_checker.py        [TODO Phase 2]
│   │   └── ecological_validator.py    [TODO Phase 2]
│   │
│   └── db/
│       ├── __init__.py                [TODO Phase 1]
│       ├── supabase_client.py         [TODO Phase 1]
│       ├── genome_repo.py             [TODO Phase 1]
│       └── session_repo.py            [TODO Phase 1]
│
├── mobile/
│   ├── package.json                   [TODO Phase 5]
│   ├── app.json                       [TODO Phase 5]
│   ├── index.js                       [TODO Phase 5]
│   │
│   └── src/
│       ├── App.tsx                    [TODO Phase 5]
│       ├── navigation/
│       │   └── RootNavigator.tsx      [TODO Phase 5]
│       ├── screens/
│       │   ├── PreSessionScreen.tsx   [TODO Phase 5]
│       │   ├── LiveHUDScreen.tsx      [TODO Phase 5]
│       │   ├── MutationReviewScreen.tsx [TODO Phase 5]
│       │   └── MirrorReportScreen.tsx  [TODO Phase 5]
│       ├── components/
│       │   ├── HookCloseBar.tsx       [TODO Phase 5]
│       │   ├── DialogOptions.tsx      [TODO Phase 5]
│       │   ├── RWIIndicator.tsx       [TODO Phase 5]
│       │   ├── ConfidenceBadge.tsx    [TODO Phase 5]
│       │   ├── PsychWarningCard.tsx   [TODO Phase 5]
│       │   ├── MomentTypeLabel.tsx    [TODO Phase 5]
│       │   ├── HiddenSignalPanel.tsx  [TODO Phase 5] Phone-only: paralinguistic stream display
│       │   └── DivergenceAlert.tsx    [TODO Phase 5] Fires when verbal ≠ paralinguistic state
│       ├── ble/
│       │   ├── BLEManager.ts          [TODO Phase 5]
│       │   └── AudioStreamer.ts        [TODO Phase 5]
│       ├── watch/
│       │   └── WatchBridge.ts         [TODO Phase 5]
│       ├── services/
│       │   ├── SessionService.ts      [TODO Phase 5]
│       │   └── HUDStateManager.ts     [TODO Phase 5]
│       └── types/
│           └── index.ts               [TODO Phase 5]
│
└── tests/
    ├── unit/
    │   ├── test_genome_resolver.py    [TODO Phase 6]
    │   ├── test_rwi_calculator.py     [TODO Phase 6]
    │   ├── test_moment_classifier.py  [TODO Phase 6]
    │   ├── test_bar_calculator.py     [TODO Phase 6]
    │   ├── test_dialog_selector.py    [TODO Phase 6]
    │   └── test_probability_engine.py [TODO Phase 6]
    ├── integration/
    │   ├── test_zone1_pipeline.py     [TODO Phase 6]
    │   ├── test_zone2_loop.py         [TODO Phase 6]
    │   └── test_zone3_pipeline.py     [TODO Phase 6]
    └── latency/
        └── test_zone2_latency.py      [TODO Phase 6] MUST PASS <400ms p95
```

---

## MODULE DEPENDENCY MAP

Read this before starting any module to understand what it needs.

```
genome_resolver    depends on: supabase_client, genome_builder, confidence_scorer, scrape_pipeline
rwi_calculator     depends on: genome (data only, no module import)
psych_review_agent depends on: genome (data only), llm_client, validity_checker, ecological_validator
cache_builder      depends on: genome (data), rwi_calculator, llm_client, psych_review_agent
session_init       depends on: genome_resolver, rwi_calculator, psych_review_agent, cache_builder, slm_warmer
session_runner     depends on: audio_bridge, moment_classifier, bar_calculator, dialog_selector, display_driver, session_logger
moment_classifier  depends on: local_classifier, slm_classifier (fallback)
dialog_selector    depends on: cache (file, not module), probability_engine, slm_runner (fallback)
bar_calculator     depends on: genome (data only)
display_driver     depends on: watch_driver | phone_driver | glasses_driver
session_analyzer   depends on: session_logger (log file), llm_client, genome (data)
practitioner_updater depends on: session_analyzer output, practitioner_profile
mirror_report      depends on: practitioner_profile (accumulated)
```

---

## HANDOFF LOG

| Date | Phase | Developer | Status | Notes |
|------|-------|-----------|--------|-------|
| April 2026 | Seed | Product | ✅ Complete | PRD, CLAUDE.md, skills, FILE_TREE created |

*Add a row every time you hand off between Claude Code sessions.*

---

*End of FILE_TREE.md*
