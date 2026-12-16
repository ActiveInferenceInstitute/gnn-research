#!/bin/sh
set -eu
exec sh "$(dirname "$0")/../packages/gnn_research/render.sh"
