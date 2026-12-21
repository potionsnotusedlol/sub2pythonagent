#!/bin/bash

COUNT=${1:-10}
PORT=${2:-8000}

# generate one todo
echo Generating $COUNT

text="asdas"

curl -X 'POST' \
  "http://localhost:${PORT}/add" \
  -H 'accept: application/json' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d "task=$text&generated=true"
