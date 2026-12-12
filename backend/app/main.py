"""HOLOCRON Forensics API. Owned by P1.

Router registration is the one place the three lanes meet, so it is deliberately
explicit: each router is tried in turn and the first one that claims a path wins.
In C0 only the stub router exists. P1 adds routes_core at C3 and routes_analytics
at Gate 3; FastAPI matches in registration order, so a real route registered
BEFORE the stub router shadows the stub automatically.
"""
from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="HOLOCRON Forensics",
    version="0.1.0",
    description=(
        "Cross-contest mistake forensics for Codeforces. Deterministic rules "
        "over public submission history: no model, no uploads, every finding "
        "traceable to the submission it came from."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # local demo only; no auth, no cookies, nothing to leak
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------- the routers
# Order matters: real routers first, stub router last as the fallback.

# C3 (P1): real core routes. Registered as soon as the module exists.
try:
    from .routes_core import router as core_router

    app.include_router(core_router)
    HAS_CORE = True
except ImportError:
    HAS_CORE = False

# Gate 3 (P1 wires it): P2's six analytics endpoints.
try:
    from .routes_analytics import router as analytics_router

    app.include_router(analytics_router)
    HAS_ANALYTICS = True
except ImportError:
    HAS_ANALYTICS = False

# C0 (P1): fixture-backed stubs for everything not yet real.
if os.environ.get("HOLOCRON_STUBS", "1") != "0":
    from .routes_stub import router as stub_router

    app.include_router(stub_router)
    HAS_STUBS = True
else:
    HAS_STUBS = False


@app.get("/", tags=["meta"])
def root():
    """What is live right now. Useful during integration and in the demo."""
    return {
        "service": "holocron-forensics",
        "docs": "/docs",
        "layers": {
            "core": HAS_CORE,
            "analytics": HAS_ANALYTICS,
            "stubs": HAS_STUBS,
        },
    }
