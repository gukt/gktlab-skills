#!/bin/zsh
set -eu
cd "$(dirname "$0")"
exec ../art-studio-cli open --project ../../../../../108-meowdoku
