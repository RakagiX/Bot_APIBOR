#!/usr/bin/env bash
echo "==================================================="
echo "    9router TokenHarbor (tokenbor) Patch"
echo "==================================================="
echo ""
python3 apply_patch.py "$@"
echo ""
echo "Selesai. Silakan restart server 9router jika sedang berjalan."
