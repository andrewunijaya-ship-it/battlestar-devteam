#!/usr/bin/env bash
# Thin wrapper for the repro loop. Every step prints what it did and fails loudly.
set -euo pipefail
cd "$(dirname "$0")"

PHP_IN_CONTAINER="docker compose exec -T app php"

wait_for_app() {
  for i in $(seq 1 60); do
    code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 http://127.0.0.1:8080/index.php || true)
    if [ "$code" != "000" ] && [ -n "$code" ]; then
      echo "app answering: $code"
      return 0
    fi
    sleep 2
  done
  echo "app did not answer on :8080 — docker compose logs app" >&2
  return 1
}

case "${1:-help}" in
  src)
    : "${MYDLV_SRC:?set MYDLV_SRC to the MyDLV checkout to copy}"
    rm -rf src
    mkdir -p src
    cp -a "$MYDLV_SRC/." src/
    echo "copied $MYDLV_SRC -> ./src (init writes into src, so it is a copy on purpose)"
    ;;
  up)
    docker compose up -d --build
    wait_for_app
    ;;
  seed)
    shift
    $PHP_IN_CONTAINER /repro/seed.php "$@"
    ;;
  before)
    # the bug as reported: station code missing -> uncaught throw -> 500 / empty body
    $PHP_IN_CONTAINER /repro/seed.php --no-station
    $PHP_IN_CONTAINER /repro/replay.php --expect="${2:-server-error}"
    ;;
  after)
    # the same request after the fix: 200 + STATUS ERROR + a message a user can act on
    $PHP_IN_CONTAINER /repro/seed.php --no-station
    $PHP_IN_CONTAINER /repro/replay.php --expect="${2:-json-error}"
    ;;
  happy)
    $PHP_IN_CONTAINER /repro/seed.php
    $PHP_IN_CONTAINER /repro/replay.php --expect=ok
    ;;
  logs)
    docker compose logs --tail=120 app
    ;;
  down)
    docker compose down
    ;;
  reset)
    docker compose down -v
    ;;
  *)
    cat <<'TXT'
usage: ./run.sh <command>

  src     copy $MYDLV_SRC into ./src (do this once, and after every branch change)
  up      build + start, wait until the app answers on :8080
  seed    prepare the fixture registrant   (flags: --no-station | --no-app | --station=CODE)
  before  seed --no-station, replay expecting a server error   (the reported bug)
  after   seed --no-station, replay expecting a JSON error     (the guarded behaviour)
  happy   seed with a station code, replay expecting STATUS OK
  logs    tail the app log (the Yii::error line and the PHP fatal land here)
  down    stop the containers            reset  stop and delete the database volume
TXT
    ;;
esac
