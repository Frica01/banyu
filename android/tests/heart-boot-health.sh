#!/usr/bin/env bash
set -euo pipefail
# Dedicated GitHub-hosted emulator only; never invoke on a connected phone.
mkdir -p android-evidence/boot-health
out=android-evidence/boot-health
exec > >(tee "$out/preflight.log") 2>&1
test "$(adb devices | awk '$2=="device"{print $1}')" = emulator-5554
test "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1
date -u
adb shell getprop > "$out/properties.txt"
adb shell dumpsys window > "$out/before-window.txt"
adb logcat -b events -d -v epoch -s am_anr:I > "$out/before-anr.txt"
home="$(adb shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME | tr -d '\r' | tail -n1)"
test "${home%%/*}" = com.google.android.apps.nexuslauncher
echo "Resolved home: $home"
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
    echo "$phase sample=$i boot=$boot animation=$anim ANR=$current focus=$focus"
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
  timeout 30s adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.HOME > "$out/recovery-start.txt"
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
bash android/tests/emulator.sh
adb logcat -b events -d -v epoch -s am_anr:I > "$out/after-test-anr.txt"
# Historical ANRs are retained; any additional ANR in original test is a failure.
diff -u "$out/ready-anr.txt" "$out/after-test-anr.txt"
echo 'PASS original Android suite and no new ANR after healthy preflight'
