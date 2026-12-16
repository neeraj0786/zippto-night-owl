#!/usr/bin/env bash
set -euo pipefail
mkdir -p data && cd data
curl -sSL -o zippto.zip https://github.com/neeraj0786/aiopen-r2-datasets/releases/download/v1/zippto_night_owl_v1.zip
unzip -o -q zippto.zip && rm zippto.zip && ls
