#!/usr/bin/env bash
set -euo pipefail
browser_deps(){ python -m pip install -r requirements-dev.txt; python -m playwright install --with-deps chromium; }
case "${1:-}" in
  android-config)
    python android/tests/check_entry.py
    ;;
  backend)
    python -m pip install -r requirements-dev.txt
    python -m unittest discover -s tests -p 'test_*.py'
    for test in network60a8 network60b4 network6411 network6412 network6413 network64bike network64sky network64home networkR13 network_gate_feedback network_expedition_variants; do python "tests/$test.py"; done
    ;;
  audio)
    node --test tests/audio_rc7.test.mjs
    ;;
  client)
    node --check static/diorama.js
    node --check static/engine.js
    node --test tests/audio_rc7.test.mjs tests/renderer40.test.mjs tests/preload60a8.test.mjs tests/motion60b3.test.mjs tests/person471.test.mjs tests/pair472.test.mjs tests/home473.test.mjs tests/landscape474.test.mjs tests/light475.test.mjs tests/poem476.test.mjs tests/playerR02.test.mjs tests/visualR03.test.mjs tests/livingR04.test.mjs tests/performanceR05.test.mjs tests/mobileR07.test.mjs tests/operationR12.test.mjs tests/memoryR14.test.mjs
    ;;
  visual)
    browser_deps
    python tests/render64rebirth.py
    python tests/player_live_r15.py
    ;;
  mobile)
    browser_deps
    python tests/mobile_live_r08.py
    ;;
  journey)
    browser_deps
    python tests/journey_final.py
    ;;
  immersive)
    browser_deps
    python tests/immersive_live.py
    ;;
  apk)
    browser_deps
    python -m unittest discover -s tests -p 'test_android_download.py'
    node --check static/apk-download.js
    trap 'docker compose logs --tail 80; docker compose down' EXIT
    docker compose config --quiet && docker compose build
    docker compose up -d --wait
    curl --fail http://127.0.0.1:8000/healthz
    tmp=$(mktemp -d)
    for f in BANYU.apk BANYU-SHA256.txt android-update.json; do
      curl --fail --silent --show-error "http://127.0.0.1:8000/downloads/$f" -o "$tmp/$f"
    done
    (cd "$tmp" && sha256sum -c BANYU-SHA256.txt)
    cmp downloads/BANYU.apk "$tmp/BANYU.apk"
    cmp downloads/android-update.json "$tmp/android-update.json"
    python tests/apk_download_live.py
    ;;
  docker)
    python -m pip install -r requirements-dev.txt
    python -m unittest discover -s tests -p 'test_deploy_rc9.py'
    trap 'docker compose -f compose.preview.yaml down; docker compose down' EXIT
    docker compose config --quiet && docker compose build
    docker compose up -d --wait
    curl --fail http://127.0.0.1:8000/healthz
    docker compose -f compose.preview.yaml config --quiet
    docker compose -f compose.preview.yaml up -d --build --wait
    curl --fail http://127.0.0.1:18000/healthz
    curl --fail http://127.0.0.1:8000/healthz
    test "$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/data"}}{{.Name}}{{end}}{{end}}' banyu-game)" = banyu-data
    test "$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/data"}}{{.Name}}{{end}}{{end}}' isle-preview-game)" = isle-preview-data
    ;;
  *) echo 'Unknown SMART group' >&2; exit 2 ;;
esac
