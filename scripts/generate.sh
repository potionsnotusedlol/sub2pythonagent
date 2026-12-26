#!/bin/bash
set -eu

COUNT=${1-10}
PORT=${2:-8000}
tags=(учёба личное планы)

if [[ ! $COUNT =~ ^[0-9]+$ ]]; then
    echo "Expected a non-negative task count" >&2
    exit 2
fi

# Compare decimal strings before Bash can wrap a signed 64-bit counter.
COUNT=${COUNT#"${COUNT%%[!0]*}"}
COUNT=${COUNT:-0}
if [[ ${#COUNT} -gt 19 || ( ${#COUNT} -eq 19 && $COUNT > 9223372036854775807 ) ]]; then
    echo "Task count exceeds 9223372036854775807" >&2
    exit 2
fi

for ((i = 0; i < 10#$COUNT; i++)); do
    curl --fail --silent --show-error \
        --data-urlencode "task=asdas" \
        --data-urlencode "tag=${tags[i % 3]}" \
        "http://localhost:${PORT}/add"
done
