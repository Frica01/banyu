#!/usr/bin/env bash
set -euo pipefail
mkdir -p android-evidence
temp="$(mktemp -d)"
GAME_DB="$temp/world.db" GAME_ALLOWED_ORIGINS="http://10.0.2.2:8771" python -m uvicorn android.tests.prefix_app:app --host 127.0.0.1 --port 8771 --log-level warning >android-evidence/server.log 2>&1 &
server=$!
logpid=""
trap 'kill "$server" 2>/dev/null || true; if [ -n "$logpid" ]; then kill "$logpid" 2>/dev/null || true; fi; rm -rf "$temp"' EXIT
for i in $(seq 1 60); do curl -fsS http://127.0.0.1:8771/healthz && break; sleep 1; done
curl -fsS http://127.0.0.1:8771/healthz
adb shell cmd overlay enable-exclusive --category com.android.internal.display.cutout.emulation.tall
adb shell cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.gestural
adb shell settings put secure show_ime_with_hard_keyboard 1
# A fresh emulator displays the OS one-time immersive education bubble over the app.
# Acknowledge it in the test fixture only, equivalent to tapping Got it once.
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell settings get secure immersive_mode_confirmations | grep -Fx confirmed
adb install android-evidence/previous.apk
adb shell run-as com.frica.banyu.android.test mkdir -p files
adb shell "run-as com.frica.banyu.android.test sh -c 'echo preserved > files/update-marker'"
adb install -r android-evidence/BANYU-test.apk
adb shell run-as com.frica.banyu.android.test cat files/update-marker | grep -F preserved
echo 'PASS same-certificate replacement preserved app data' | tee android-evidence/update-evidence.txt
adb install -r android-evidence/instrumentation.apk
# Observe the entire instrumentation interval, not only the last 1000 lines.
adb logcat -b all -v threadtime >android-evidence/logcat-full.txt 2>&1 &
logpid=$!
adb shell dumpsys window >android-evidence/window-before.txt
adb shell dumpsys meminfo >android-evidence/memory-before.txt
set +e
adb shell am instrument -w com.frica.banyu.android.test.test/androidx.test.runner.AndroidJUnitRunner | tee android-evidence/emulator-result.txt
instrument=${PIPESTATUS[0]}
for name in android-login android-home android-return-confirm android-native-exit android-js-timeout; do
  if adb shell run-as com.frica.banyu.android.test test -f "files/$name.png"; then
    adb exec-out run-as com.frica.banyu.android.test cat "files/$name.png" > "android-evidence/$name.png"
  fi
done
adb shell dumpsys window > android-evidence/window-state.txt
adb logcat -d -t 1000 > android-evidence/logcat.txt
adb shell dumpsys activity processes >android-evidence/processes-after.txt
adb shell dumpsys meminfo >android-evidence/memory-after.txt
adb shell dumpsys cpuinfo >android-evidence/cpu-after.txt
adb shell dumpsys activity lastanr >android-evidence/last-anr.txt
kill "$logpid" 2>/dev/null || true
wait "$logpid" 2>/dev/null || true
logpid=""
set -e
test "$instrument" -eq 0
grep -F 'OK (3 tests)' android-evidence/emulator-result.txt
for name in android-login android-home android-return-confirm android-native-exit; do test -s "android-evidence/$name.png"; done
