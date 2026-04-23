# FILE_TREE.md — Pantheon 2.0 Project Structure
**Machine-readable reference for Claude Code context management.**
**Update this file whenever you create, rename, or delete a module.**

---

## BUILD STATUS

| Phase | Modules | Status |
|-------|---------|--------|
| Phase 1: Foundation | db/, genome/, rwi/, harness/ | ✅ Complete — 33/33 tests passing |
| Phase 2: Zone 1 Pipeline | psych_review/, dialog/cache_builder, session/session_init | ✅ Complete — 60/60 tests passing |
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
├── FILE_TREE.md                       [SEED] This file — updated each phase
├── HANDOFF_phase2.md                  [✅ Phase 2] Phase 2 handoff — read before Phase 3
├── harness.config.json                [SEED] LLM provider config
├── .env.example                       [SEED] Environment variable template
│
├── skills/
│   ├── harness-orchestrator/
│   │   ├── SKILL.md                   [SEED] Zone 1/3 orchestration spec
│   │   └── prompts/
│   │       ├── zone1_cache_builder.txt        [✅ Phase 2] Full cache builder prompt
│   │       └── zone3_session_analyzer.txt     [✅ Phase 2] Full session analyzer prompt
│   └── adversarial-psychologist/
│       ├── SKILL.md                   [SEED] Psych review agent spec
│       └── prompts/
│           ├── validity_review.txt            [✅ Phase 2] Full validity review prompt
│           └── ecological_validity_review.txt [✅ Phase 2] Full ecological review prompt
│
├── db/
│   └── schema_v2.sql                  [✅ Phase 1] 6 new tables; v1 agent_genomes untouched
│
├── backend/
│   ├── main.py                        [✅ Phase 1] FastAPI: /health, /session/prepare, /session/close, /session/{id}/analysis, /session/{id}/mutation/confirm
│   ├── requirements.txt               [✅ Phase 1]
│   │
│   ├── harness/
│   │   ├── __init__.py                [✅ Phase 1]
│   │   ├── harness_runner.py          [✅ Phase 1] Zone 1+3 orchestration; asyncio.gather for parallel steps
│   │   ├── llm_client.py              [✅ Phase 1] Provider-agnostic factory
│   │   ├── harness_config.py          [✅ Phase 1] JSON loader; PsychReviewConfig included
│   │   └── providers/
│   │       ├── anthropic_provider.py  [✅ Phase 1] Async + prompt caching (cache_control: ephemeral)
│   │       ├── openai_provider.py     [✅ Phase 1] Async
│   │       ├── gemini_provider.py     [✅ Phase 1] Sync wrapped in asyncio executor
│   │       └── lmstudio_provider.py   [✅ Phase 1] OpenAI-compat, no API key
│   │
│   ├── genome/
│   │   ├── __init__.py                [✅ Phase 1]
│   │   ├── genome_resolver.py         [✅ Phase 1] Priority: Supabase → scrape → intake; never raises
│   │   ├── genome_builder.py          [✅ Phase 1] Rule-based 18-param derivation; optional v1 culture import
│   │   ├── genome_writer.py           [✅ Phase 1] MUTATION GATE — hardcoded, no bypass
│   │   ├── parameter_definitions.py   [✅ Phase 1] All 18 params + ObservedState + DeltaSignal + RWI + GenomeBundle
│   │   ├── confidence_scorer.py       [✅ Phase 1] HIGH/MEDIUM/LOW + apply_low_confidence_penalty()
│   │   └── scrape_pipeline/
│   │       ├── __init__.py            [✅ Phase 1]
│   │       ├── linkedin_scraper.py    [✅ Phase 1] Playwright stub — structure done, impl TODO
│   │       ├── instagram_scraper.py   [✅ Phase 1] Playwright stub — structure done, impl TODO
│   │       └── signal_extractor.py    [✅ Phase 1] Bilingual EN+ID keyword sets; all signal types
│   │
│   ├── signal_delta/
│   │   ├── __init__.py                [✅ Phase 1]
│   │   └── delta_pipeline.py          [✅ Phase 1] DeltaScraper + DeltaClassifier + ObservedStateInjector + facade
│   │   NOTE: guide FILE_TREE has 3 files (delta_scraper, delta_classifier, observed_state_injector)
│   │         consolidated to delta_pipeline.py — refactor in Phase 6 if needed
│   │
│   ├── session/
│   │   ├── __init__.py                [✅ Phase 1]
│   │   ├── session_models.py          [✅ Phase 1] SessionRecord, SessionEvent, ParalinguisticSnapshot
│   │   ├── session_init.py            [✅ Phase 2] PreSessionScreenPayload; ConfidenceBadge always present; GO gating
│   │   ├── session_runner.py          [TODO Phase 3] Zone 2 event loop — two parallel streams
│   │   ├── session_logger.py          [TODO Phase 3] 30s snapshots + events
│   │   └── session_analyzer.py        [TODO Phase 4] Zone 3 log analysis
│   │
│   ├── audio/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   ├── audio_bridge.py            [TODO Phase 3] BLE receiver stub from Plaud Note Pro
│   │   ├── audio_buffer.py            [TODO Phase 3] 50ms chunks; routes to Stream A and B
│   │   ├── transcription_engine.py    [TODO Phase 3] Stream A: Whisper small → transcript
│   │   ├── audio_signal_processor.py  [TODO Phase 3] Stream B: raw audio → feature vectors
│   │   └── paralinguistic_extractor.py [TODO Phase 3] speech_rate/volume/pause/tension/cadence
│   │
│   ├── classifier/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   ├── moment_classifier.py       [TODO Phase 3] Dispatcher: local_classifier → slm_classifier fallback
│   │   ├── local_classifier.py        [TODO Phase 3] Rule-based 6-type from transcript signals
│   │   ├── slm_classifier.py          [TODO Phase 3] SLM fallback for ambiguous moments
│   │   └── divergence_detector.py     [TODO Phase 3] Verbal vs. paralinguistic → DivergenceAlert
│   │
│   ├── slm/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   ├── slm_warmer.py              [TODO Phase 3] Pre-load + warm-up inference
│   │   ├── slm_runner.py              [TODO Phase 3] asyncio.wait_for 350ms timeout
│   │   ├── slm_adapter.py             [TODO Phase 3] Live-state adaptation pass on cache foundations
│   │   └── slm_config.py             [TODO Phase 3] Model path + quantization settings
│   │
│   ├── rwi/
│   │   ├── __init__.py                [✅ Phase 1]
│   │   └── rwi_calculator.py         [✅ Phase 1] 4 components; delta signal adjustment; weighted formula
│   │
│   ├── bars/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   └── bar_calculator.py         [TODO Phase 3] Hook/Close bar update + genome modifiers
│   │
│   ├── dialog/
│   │   ├── __init__.py                [✅ Phase 2]
│   │   ├── cache_builder.py           [✅ Phase 2] Zone 1 LLM call → validate → fill → probability adjust
│   │   ├── dialog_selector.py         [TODO Phase 3] Cache lookup + slm_adapter adaptation pass
│   │   └── probability_engine.py      [✅ Phase 2] Confidence compression + genome adjustments + RWI modifiers
│   │
│   ├── display/
│   │   ├── __init__.py                [TODO Phase 3]
│   │   ├── display_driver.py          [TODO Phase 3] Abstract base — all HUD calls go through here
│   │   ├── watch_driver.py            [TODO Phase 3] Bars + 3-word trigger + haptic
│   │   ├── phone_driver.py            [TODO Phase 3] Full HUD + HiddenSignalPanel
│   │   └── glasses_driver.py          [TODO Phase 3] STUB — logs calls, no render
│   │
│   ├── practitioner/
│   │   ├── __init__.py                [TODO Phase 4]
│   │   ├── practitioner_profile.py    [TODO Phase 4] 10 practitioner parameters
│   │   ├── practitioner_updater.py    [TODO Phase 4] Update from session log
│   │   └── mirror_report.py           [TODO Phase 4] 4-observation post-session report (NEVER on live HUD)
│   │
│   ├── psych_review/
│   │   ├── __init__.py                [✅ Phase 2]
│   │   ├── psych_review_agent.py      [✅ Phase 2] Orchestrates validity + ecological → PsychReviewReport
│   │   ├── validity_checker.py        [✅ Phase 2] Rule-based genome validity; 6 check types
│   │   └── ecological_validator.py    [✅ Phase 2] Indonesian B2B flags; 5 flag types (4 base + agreeableness conditional)
│   │
│   └── db/
│       ├── __init__.py                [✅ Phase 1]
│       ├── supabase_client.py         [✅ Phase 1] lru_cache singleton; raises if env vars missing
│       ├── genome_repo.py             [✅ Phase 1] CRUD + mutation log + last_scrape_timestamp; lazy client
│       └── session_repo.py            [✅ Phase 1] Session lifecycle + fire-and-forget Zone 2 writes; lazy client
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
│       │   ├── PreSessionScreen.tsx   [TODO Phase 5] Renders PreSessionScreenPayload from session_init
│       │   ├── LiveHUDScreen.tsx      [TODO Phase 5]
│       │   ├── MutationReviewScreen.tsx [TODO Phase 5]
│       │   └── MirrorReportScreen.tsx  [TODO Phase 5] Post-session only — never live HUD
│       ├── components/
│       │   ├── HookCloseBar.tsx       [TODO Phase 5]
│       │   ├── DialogOptions.tsx      [TODO Phase 5]
│       │   ├── RWIIndicator.tsx       [TODO Phase 5]
│       │   ├── ConfidenceBadge.tsx    [TODO Phase 5] ALWAYS shown on genome-derived screens
│       │   ├── PsychWarningCard.tsx   [TODO Phase 5]
│       │   ├── MomentTypeLabel.tsx    [TODO Phase 5]
│       │   ├── HiddenSignalPanel.tsx  [TODO Phase 5] Phone-only: Stream B paralinguistic display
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
    │   ├── test_genome_resolver.py    [✅ Phase 1] 18 tests
    │   ├── test_rwi_calculator.py     [✅ Phase 1] 15 tests (incl. mutation gate)
    │   ├── test_moment_classifier.py  [TODO Phase 3]
    │   ├── test_bar_calculator.py     [TODO Phase 3]
    │   ├── test_dialog_selector.py    [TODO Phase 3]
    │   └── test_probability_engine.py [✅ Phase 2 — in test_zone1_pipeline.py]
    ├── integration/
    │   ├── test_zone1_pipeline.py     [✅ Phase 2] 27 tests: PsychReview(9) + ProbEngine(5) + CacheBuilder(5) + SessionInit(8)
    │   ├── test_zone2_loop.py         [TODO Phase 3]
    │   └── test_zone3_pipeline.py     [TODO Phase 4]
    └── latency/
        └── test_zone2_latency.py      [TODO Phase 3] MUST PASS <400ms p95
```

---

## MODULE DEPENDENCY MAP

```
genome_resolver       depends on: supabase_client, genome_builder, confidence_scorer, scrape_pipeline
rwi_calculator        depends on: genome (data only)
psych_review_agent    depends on: genome (data only), validity_checker, ecological_validator
                      [LLM overlay handled by harness_runner separately]
cache_builder         depends on: genome (data), rwi_calculator (data), llm_client, probability_engine
session_init          depends on: genome_resolver (data), rwi_calculator (data), psych_review_agent, cache_builder
session_runner        depends on: audio_bridge, moment_classifier, bar_calculator, dialog_selector, display_driver, session_logger
audio_buffer          depends on: nothing
audio_bridge          depends on: audio_buffer
transcription_engine  depends on: audio_buffer (Stream A)
audio_signal_processor depends on: audio_buffer (Stream B)
paralinguistic_extractor depends on: audio_signal_processor
moment_classifier     depends on: local_classifier, slm_classifier (fallback), observed_state
divergence_detector   depends on: observed_state (verbal + paralinguistic fields)
slm_runner            depends on: slm_config
slm_warmer            depends on: slm_runner, slm_config
slm_adapter           depends on: slm_runner, cache (data), observed_state (data)
dialog_selector       depends on: cache (file), slm_adapter, probability_engine
bar_calculator        depends on: genome (data), observed_state (data)
display_driver        depends on: watch_driver | phone_driver | glasses_driver
session_analyzer      depends on: session_logger (data), llm_client, genome (data)
practitioner_updater  depends on: session_analyzer output, practitioner_profile
mirror_report         depends on: practitioner_profile (accumulated)
```

---

## HANDOFF LOG

| Date | Phase | Status | Notes |
|------|-------|--------|-------|
| April 2026 | Seed v1.1 | ✅ Complete | PRD, CLAUDE.md, skills, FILE_TREE created |
| April 2026 | Phase 1: Foundation | ✅ Complete | 33/33 tests. DB lazy client fix applied. |
| April 2026 | Phase 2: Zone 1 Pipeline | ✅ Complete | 60/60 tests. See HANDOFF_phase2.md. |

---

*End of FILE_TREE.md*
