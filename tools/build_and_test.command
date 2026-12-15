#!/bin/bash
# Builds the Mac .dmg, then runs the real update test (see tools/test_update.command).
cd "$(dirname "$0")/.."
bash "./Build Mac dmg.command" && bash tools/test_update.command
