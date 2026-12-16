#!/bin/sh
set -eu

tag=${1:-}
if ! printf '%s\n' "$tag" | grep -Eq '^sha-[0-9a-f]{40}$'; then
    printf 'Usage: sh deploy.sh sha-<40 lowercase hex digits>\n' >&2
    exit 2
fi

cd "$(dirname "$0")"
export APP_IMAGE_TAG="$tag"

compose() {
    docker compose --env-file .env -f compose.yaml "$@"
}

domain=$(compose config --format json | python3 -c 'import json, sys; print(json.load(sys.stdin)["services"]["proxy"]["environment"]["APP_DOMAIN"])')
if ! printf '%s\n' "$domain" | grep -Eq '^[A-Za-z0-9]+([.-][A-Za-z0-9]+)*\.[A-Za-z0-9]+$'; then
    printf 'APP_DOMAIN must be a DNS hostname.\n' >&2
    exit 2
fi

compose pull
compose up -d --wait --wait-timeout 120 db
compose run --rm --no-deps app alembic upgrade head
compose up -d --wait --wait-timeout 120

attempt=0
until curl --fail --silent --show-error --max-time 10 "https://$domain/health"; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 24 ]; then
        printf 'HTTPS health check failed for %s\n' "$domain" >&2
        exit 1
    fi
    sleep 5
done
printf '\nDeployed %s\n' "$tag"
