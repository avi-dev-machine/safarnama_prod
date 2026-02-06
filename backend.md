# backend.md — SAFARNAMA Backend (LLM-Executable Architecture Spec)

> Purpose: This document is written so that an LLM, engineering agent, or backend team can clearly understand:
>
> * WHAT to build
> * WHERE each responsibility lives
> * HOW each component connects
> * HOW data and control flows end-to-end
> * HOW to extend system phase-wise

This is the authoritative, instruction-grade backend blueprint for SAFARNAMA using FastAPI + Supabase. This version explicitly avoids Redis, in-memory caching, or external cache layers.

---

## 1. Global System Contract

SYSTEM = FastAPI backend that orchestrates AI, travel planning, booking, safety, and journaling using Supabase as system of record.

Backend responsibilities:

* Orchestrate all business logic
* Act as integration hub
* Enforce auth, security, and domain rules
* Persist all system state
* Trigger background jobs

Frontend NEVER talks directly to external providers.
ALL external APIs are accessed ONLY via backend.

FastAPI = CONTROL PLANE
Supabase = DATA PLANE
External APIs = DATA SOURCES

---

## 2. Core Runtime Topology

CLIENT (Web/Mobile)
→ FastAPI API Layer
→ Auth & Security Layer
→ Chat Orchestrator (Primary Brain)
→ Domain Services
→ Integration Adapters
→ Background Workers
→ Supabase (Postgres + Storage + Realtime)

---

## 3. Mandatory Folder-to-Responsibility Map

Each folder MUST map to a single responsibility.

app/api/            = HTTP + WebSocket endpoints ONLY
app/domain/         = Pure business logic (NO HTTP, NO external APIs)
app/services/       = Cross-domain orchestration logic
app/integrations/   = External API adapters ONLY
app/workers/        = Async/background jobs ONLY
app/db/             = Supabase + repository abstraction
app/core/           = Auth, config, middleware, logging

LLM RULE: NEVER mix responsibilities across layers.

---

## 4. Authentication & Identity (SYSTEM GATE)

OWNER: app/core/security.py

WHAT:

* Validate Supabase JWT
* Extract user_id
* Enforce authenticated context

FLOW:
Client JWT
→ FastAPI Middleware
→ Validate with Supabase public key
→ Inject user_id into request context
→ Domain services always receive user_id

LLM RULE:
NO domain function may execute without user_id.

---

## 5. Chat Orchestrator (SYSTEM BRAIN)

OWNER: app/domain/chat + app/services/ai_service.py

PURPOSE:
Chat is the PRIMARY ENTRY POINT for most system actions.

WHAT IT DOES:

* Accepts user messages
* Maintains conversation state
* Classifies intent
* Routes to correct domain service
* Aggregates final response

FLOW:
POST /chat/message
→ Save user message
→ Load user + active trip context
→ Intent Classification
→ Tool Routing
→ Domain Execution
→ Save assistant response
→ Return structured reply

INTENTS:

* PLAN_TRIP
* UPDATE_ITINERARY
* SEARCH_BOOKING
* CONFIRM_BOOKING
* SAFETY_QUERY
* JOURNAL_ACTION
* SUPPORT

LLM RULE:
ALL user intent MUST be routed via Chat Orchestrator.

---

## 6. Trip Domain (STATE OWNER)

OWNER: app/domain/trips

WHAT:

* Create/update trips
* Manage trip lifecycle

TABLES:

* trips

FLOW:
Chat → TripService.create_trip()
Chat → TripService.update_trip()

Trip = ROOT AGGREGATE for most actions.

LLM RULE:
Most downstream logic requires active trip_id.

---

## 7. Itinerary & Routing Engine

OWNER: app/domain/itinerary + app/integrations/maps

WHAT:

* Fetch route options
* Score routes
* Build multi-day itineraries

FLOW:
Chat
→ ItineraryService.generate()
→ MapsAdapter.fetch_routes()
→ RouteScoringService.score()
→ AI formats itinerary
→ Persist itineraries

SCORING FACTORS:

* Time
* Cost
* Scenic
* User preferences

LLM RULE:
ItineraryService NEVER calls Maps API directly.
Must go via MapsAdapter.

---

## 8. Booking & Payments Engine (CRITICAL SYSTEM)

OWNER: app/domain/booking + app/integrations/booking_providers + app/integrations/payments

WHAT:

* Search offers
* Normalize providers
* Initiate payments
* Confirm bookings

FLOW:
Chat
→ BookingService.search()
→ ProviderAdapters
→ Normalize offers

User selects offer
→ BookingService.initiate_payment()
→ PaymentAdapter

Payment webhook
→ WebhookHandler
→ Confirm booking
→ Upload ticket
→ Save booking + wallet_documents

LLM RULES:

* All booking flows must be idempotent
* Payment confirmation is source of truth

---

## 9. Wallet & Documents

OWNER: app/domain/wallet

WHAT:

* Store tickets
* Upload to Supabase Storage
* Link to bookings

FLOW:
Booking confirmed
→ WalletService.upload_document()
→ Supabase Storage
→ wallet_documents table

---

## 10. Safety & Alerts Engine (PROACTIVE SYSTEM)

OWNER: app/domain/alerts + app/workers/alert_scheduler.py

WHAT:

* Poll external APIs
* Match alerts to trips
* Push notifications

WORKER FLOW:
Scheduler
→ Fetch active trips
→ Weather/Transport APIs
→ Match geo + time
→ Create alert
→ Push notification
→ Persist alert

LLM RULE:
Alerts are ALWAYS async via workers.

---

## 11. AI Travel Journal

OWNER: app/domain/journal + app/workers/journal_summarizer.py

WHAT:

* Auto-log activities
* Store media
* Generate AI summaries

FLOW:
Trip activity
→ JournalService.log()
→ Store raw entry
→ Background summarizer
→ Generate ai_summary

---

## 12. Notifications System

OWNER: app/services/notification_service.py

WHAT:

* Abstract push mechanisms
* Handle realtime + websocket delivery

CHANNELS:

* Supabase Realtime
* Web Push
* Firebase (optional)
* WebSocket (FastAPI)

LLM RULE:
All push logic must go via NotificationService.
Realtime chat + alerts must support WebSocket streaming.

---

## 13. Background Workers & Queues

OWNER: app/workers

WORKERS:

* alert_scheduler
* journal_summarizer
* booking_sync
* provider_health_check
* payment_reconciliation
* receipt_generator

QUEUE:

* Celery or RQ

LLM RULE:
Long-running tasks NEVER block API threads.

---

## 14. Database & RLS (DATA AUTHORITY)

OWNER: Supabase + app/db/repositories

WHAT:

* Postgres as source of truth
* RLS for user isolation
* Soft deletes for compliance
* Audit trails for critical tables

RULES:

* All tables scoped by user_id
* Backend still passes user_id
* DB enforces final security
* Enable row change auditing for:

  * bookings
  * payments
  * wallet_documents
  * trips

Support:

* Data export
* Right-to-delete (GDPR-style)

---

## 15. Observability & Resilience

WHAT:

* Central logging
* Distributed tracing (OpenTelemetry)
* External API circuit breakers
* Retries with backoff
* Health checks + readiness probes
* SLA/SLO monitoring

LLM RULE:
Every integration adapter must implement:

* timeout
* retry
* fallback

Every service must expose:

* /health
* /metrics

---

## 16. Phase-wise Feature Activation

PHASE 1 (MVP):

* Chat
* Trips
* Itinerary
* Limited Booking
* Alerts
* WebSocket chat

PHASE 2:

* AR adapters
* Community
* Multi-modal chat
* Reviews & tips

PHASE 3:

* Subscriptions
* Token/Web3
* Sponsored content
* Advanced personalization

LLM RULE:
Code must be modular so Phase 2/3 plug in without refactor.

---

## 17. End-to-End Control Flow (MASTER)

User Message
→ API Layer
→ Auth
→ Chat Orchestrator
→ Domain Service
→ Integration Adapter
→ DB Persistence
→ Background Jobs
→ Notifications
→ Response to Client

This is the ONLY allowed execution pattern.

---

## 18. Absolute Engineering Rules

* No direct external API calls from domain
* No business logic in API routes
* No long tasks in request thread
* All writes must be auditable
* All booking/payment flows idempotent
* Strict API versioning
* Rate limiting on public endpoints
* Feature flags for phased rollout

---

## 19. LLM Instruction Summary

If you are an LLM building this backend:

1. Implement FastAPI as orchestration layer
2. Treat Chat Orchestrator as system brain
3. Treat Supabase as system of record
4. Enforce folder responsibility boundaries
5. Route ALL user actions through chat + domain services
6. Use workers for all polling + heavy tasks
7. Design for phased expansion

This document is the authoritative backend execution spec for SAFARNAMA.
