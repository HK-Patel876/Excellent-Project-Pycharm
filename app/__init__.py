"""Top-level app package that re-exports backend.app modules for compatibility.

This project places the main backend in `backend/app`. Some modules (like
`ai_engine`) import `app.*` at top-level; to avoid changing many imports we
re-export the most-used components here.
"""
# Intentionally empty — subpackages provide re-exports.
