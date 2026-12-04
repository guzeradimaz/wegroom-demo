#!/usr/bin/env bash
# Deploys public/ to https://guzerchuk.site/demo/wegroom/
exec "$(dirname "$0")/../deploy.sh" wegroom "$@"
