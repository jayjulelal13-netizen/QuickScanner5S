#!/usr/bin/env python3
"""Keep the floating scanner overlay visible when Android stops MediaProjection."""
import os
from pathlib import Path

project_dir = Path(os.environ["PROJECT_DIR"])
target = project_dir / "app/src/main/java/com/example/screener/OverlayService.kt"
if not target.is_file():
    raise SystemExit(f"OverlayService.kt not found: {target}")

source = target.read_text(encoding="utf-8")
old = '''                "CAPTURE_STOPPED" -> {
                    removeOverlayNow()
                    resetState()
                }'''
new = '''                "CAPTURE_STOPPED" -> {
                    // Android ended this MediaProjection session. Keep the
                    // floating overlay alive so the user can see the state
                    // and return to MainActivity to grant a fresh session.
                    nextSignal = "NO TRADE"
                    nextConfidence = 0
                    nextTrend = "WAITING"
                    signalLocked = false
                    status = "CAPTURE STOPPED"
                    ensureOverlay()
                    updateOverlay()
                }'''

if old in source:
    source = source.replace(old, new, 1)
elif new not in source:
    raise SystemExit("Expected CAPTURE_STOPPED handler not found; refusing unsafe patch")

target.write_text(source, encoding="utf-8")
print("Capture-stop overlay fix applied.")
