#!/usr/bin/env bash
# Download the practice datasets from Kaggle into data/raw/.
#
#   bash scripts/download_data.sh healthcare      # prasad22/healthcare-dataset
#   bash scripts/download_data.sh noshow          # medical appointment no-shows
#   bash scripts/download_data.sh olist           # normalized 9-table e-commerce set
#   bash scripts/download_data.sh all
#
# Requires the Kaggle CLI, authenticated:
#   pip install kaggle
#   # kaggle.com -> avatar -> Settings -> API -> Create New Token  (downloads kaggle.json)
#   mkdir -p ~/.config/kaggle && mv ~/Downloads/kaggle.json ~/.config/kaggle/
#   chmod 600 ~/.config/kaggle/kaggle.json
#
# On a Chromebook: a file downloaded in the Chrome browser lands in Chrome OS Downloads,
# not in your Linux home. In the Files app, right-click it -> "Copy to Linux files" first.
#
# data/ is gitignored on purpose. Commit the script that fetches data, never the data.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$HERE/data/raw"
WHICH="${1:-healthcare}"

if ! command -v kaggle >/dev/null 2>&1; then
    echo "Kaggle CLI not found. Install it with:  pip install kaggle"
    echo "Then create an API token at kaggle.com -> Settings -> API."
    exit 1
fi

mkdir -p "$OUT"

fetch() {
    local slug="$1" subdir="$2"
    echo "==> $slug -> data/raw/$subdir"
    mkdir -p "$OUT/$subdir"
    # If a slug has changed, find the current one with:  kaggle datasets list -s "<name>"
    kaggle datasets download -d "$slug" -p "$OUT/$subdir" --unzip
}

case "$WHICH" in
    healthcare) fetch "prasad22/healthcare-dataset" "healthcare" ;;
    noshow)     fetch "joniarroba/noshowappointments" "noshow" ;;
    olist)      fetch "olistbr/brazilian-ecommerce" "olist" ;;
    all)
        fetch "prasad22/healthcare-dataset" "healthcare"
        fetch "joniarroba/noshowappointments" "noshow"
        fetch "olistbr/brazilian-ecommerce" "olist"
        ;;
    *)
        echo "Unknown dataset '$WHICH'. Options: healthcare | noshow | olist | all"
        exit 1
        ;;
esac

echo
echo "Done. Files in $OUT/"
ls -la "$OUT"
