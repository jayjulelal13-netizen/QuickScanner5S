#!/usr/bin/env python3
"""Keep the floating scanner overlay visible when Android stops MediaProjection."""
import os
from pathlib import Path

target = Path(os.environ["PROJECT_DIR"]) / "app/src/main/java/com/example/screener/OverlayService.kt"
if not target.is_file():
    raise SystemExit(f"OverlayService.kt not found: {target}")

source = target.read_text(encoding="utf-8")
marker = '"CAPTURE_STOPPED" -> {'
start = source.find(marker)
if start < 0:
    raise SystemExit("CAPTURE_STOPPED handler not found in build source")

# Find the handler's closing brace by matching the block's brace depth.
open_brace = source.find("{", start)
depth = 0
end = -1
for i in range(open_brace, len(source)):
    if source[i] == "{":
        depth += 1
    elif source[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end < 0:
    raise SystemExit("CAPTURE_STOPPED handler has unbalanced braces")

replacement = '''"CAPTURE_STOPPED" -> {
                    // Android ended this MediaProjection session. Keep the
                    // floating overlay visible while a fresh user-approved
                    // screen-capture session is requested from MainActivity.
                    nextSignal = "NO TRADE"
                    nextConfidence = 0
                    nextTrend = "WAITING"
                    signalLocked = false
                    status = "CAPTURE STOPPED"
                    ensureOverlay()
                    updateOverlay()
                }'''
source = source[:start] + replacement + source[end:]
target.write_text(source, encoding="utf-8")
print("Capture-stop overlay fix applied.")
