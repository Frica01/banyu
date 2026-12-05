#!/usr/bin/env bash
set -euo pipefail
# Dedicated GitHub-hosted emulator only; never invoke on a connected phone.
mkdir -p android-evidence/boot-health
out=android-evidence/boot-health
exec > >(tee "$out/preflight.log") 2>&1
# Always retain final state, even if a prerequisite or original instrumentation fails.
finish_health(){
  rc=$?
  trap - EXIT
  set +e
  echo "FINAL health exit=$rc at $(date -u +%FT%TZ)"
  timeout 15s adb shell dumpsys window > "$out/final-window.txt" 2>&1
  timeout 15s adb shell dumpsys activity activities > "$out/final-activities.txt" 2>&1
  timeout 15s adb logcat -b events -d -v epoch -s am_anr:I > "$out/final-anr.txt" 2>&1
  timeout 15s adb exec-out screencap -p > "$out/final-screen.png" 2>/dev/null
  exit "$rc"
}
trap finish_health EXIT
test "$(adb devices | awk '$2=="device"{print $1}')" = emulator-5554
test "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1
date -u
adb shell getprop > "$out/properties.txt"
adb shell dumpsys window > "$out/before-window.txt"
adb logcat -b events -d -v epoch -s am_anr:I > "$out/before-anr.txt"
# Boot-completed is not equivalent to user HOME being available.
# Allow a bounded transition from FallbackHome without treating it as launcher health.
home=""
deadline=$((SECONDS+150))
i=0
while ((SECONDS<deadline)); do
  i=$((i+1))
  log="$out/home-resolve-$i.txt"
  rc=0
  timeout 10s adb shell cmd package resolve-activity --brief --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME > "$log" 2>&1 || rc=$?
  timeout 10s adb shell dumpsys window > "$out/home-$i-window.txt" 2>&1 || true
  focus="$(grep -m1 'mCurrentFocus=' "$out/home-$i-window.txt" || true)"
  candidate="$(tr -d '\r' < "$log" | grep -E '^com\.google\.android\.apps\.nexuslauncher/[A-Za-z0-9_.$]+$' | tail -n1 || true)"
  echo "$(date -u +%FT%TZ) HOME resolve sample=$i rc=$rc focus=$focus"
  cat "$log"
  if [[ "$rc" == 0 && -n "$candidate" ]]; then home="$candidate"; break; fi
  sleep 4
done
if [[ -z "$home" ]]; then echo 'FAIL real Launcher HOME did not resolve within 150s'; exit 1; fi
echo "Resolved real HOME: $home"
# Wait for actual launcher focus before configuring display; a known launcher ANR
# is handled by the existing one-shot recovery below, not suppressed.
# Apply the original test's display configuration before stability checks.
# Original emulator.sh repeats these same settings, and all its tests stay intact.
adb shell cmd overlay enable-exclusive --category com.android.internal.display.cutout.emulation.tall
adb shell cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.gestural
adb shell settings put secure show_ime_with_hard_keyboard 1
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell dumpsys window > "$out/configured-window.txt"
stable_home(){
  local phase="$1" stable=0 baseline current focus boot anim
  timeout 15s adb logcat -b events -d -v epoch -s am_anr:I > "$out/$phase-start-anr.txt" || return 1
  baseline="$(grep -c 'am_anr' "$out/$phase-start-anr.txt" || true)"
  for i in $(seq 1 15); do
    boot="$(timeout 10s adb shell getprop sys.boot_completed | tr -d '\r')" || return 1
    anim="$(timeout 10s adb shell getprop init.svc.bootanim | tr -d '\r')" || return 1
    timeout 15s adb shell dumpsys window > "$out/$phase-$i-window.txt" || return 1
    focus="$(grep -m1 'mCurrentFocus=' "$out/$phase-$i-window.txt" || true)"
    timeout 15s adb logcat -b events -d -v epoch -s am_anr:I > "$out/$phase-$i-anr.txt" || return 1
    current="$(grep -c 'am_anr' "$out/$phase-$i-anr.txt" || true)"
    echo "$(date -u +%FT%TZ) $phase sample=$i boot=$boot animation=$anim ANR=$current focus=$focus"
    # A new ANR is a real preflight failure, not a dialog to hide.
    if ((current != baseline)); then return 1; fi
    if [[ "$boot" == 1 && "$anim" == stopped && "$focus" == *com.google.android.apps.nexuslauncher/* && "$focus" != *"Not Responding"* ]]; then
      stable=$((stable+1))
      if ((stable>=5)); then return 0; fi
    else
      stable=0
      if [[ "$focus" == *"Not Responding"* ]]; then return 1; fi
    fi
    sleep 4
  done
  return 1
}
if ! stable_home initial; then
  echo "Initial launcher health failed. Preserve evidence and recover the disposable system process once."
  adb shell dumpsys activity activities > "$out/recovery-before-activities.txt"
  adb shell dumpsys window > "$out/recovery-before-window.txt"
  # Restart only the known launcher on this disposable emulator; never suppress ANR reporting.
  adb shell am force-stop com.google.android.apps.nexuslauncher
  timeout 30s adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.HOME -n "$home" > "$out/recovery-start.txt" 2>&1
  cat "$out/recovery-start.txt"
  stable_home recovered || { echo 'FAIL launcher not healthy after one recovery'; exit 1; }
fi
# Deliver a real HOME key and require stable, responsive HOME again.
timeout 10s adb shell input keyevent KEYCODE_HOME
stable_home input || { echo 'FAIL launcher not stable after actual HOME input'; exit 1; }
adb shell dumpsys window > "$out/ready-window.txt"
adb logcat -b events -d -v epoch -s am_anr:I > "$out/ready-anr.txt"
adb exec-out screencap -p > "$out/ready-home.png"
echo 'PASS launcher boot, focus, five stable samples and actual HOME input before any APK install'
# Execute every original install, replacement, instrumentation and PNG assertion.
instrument_rc=0
bash android/tests/emulator.sh || instrument_rc=$?
adb logcat -b events -d -v epoch -s am_anr:I > "$out/after-test-anr.txt"
# Preserve the full logs; compare event rows (logcat buffer headers may differ).
grep 'am_anr' "$out/ready-anr.txt" > "$out/ready-anr-events.txt" || true
grep 'am_anr' "$out/after-test-anr.txt" > "$out/after-test-anr-events.txt" || true
anr_rc=0
diff -u "$out/ready-anr-events.txt" "$out/after-test-anr-events.txt" || anr_rc=$?
echo "Original suite exit=$instrument_rc, ANR comparison exit=$anr_rc"
test "$instrument_rc" -eq 0
test "$anr_rc" -eq 0
echo 'PASS original Android suite and no new ANR after healthy preflight'
