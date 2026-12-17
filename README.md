# Termux APK Toolkit

Kivy GUI frontend for submitting APKTool commands to Termux. Use only with APKs you own or are authorized to inspect/modify.

## Project files
- `main.py`: Kivy interface and Termux RUN_COMMAND service invocation
- `buildozer.spec`: Buildozer Android configuration
- `.github/workflows/build.yml`: GitHub Actions debug build

## Important compatibility notes
1. Install the Termux app from a trusted/current source and open it once.
2. The Android app and Termux must both be allowed to access the shared `MT22` directory.
3. Android 11+ storage restrictions mean legacy READ/WRITE storage permissions may not provide broad access on every device. If the file chooser cannot see files, use Android's system file picker/SAF in a future revision or adjust the app's supported storage access.
4. Termux must allow external apps to run commands, and the Android app must have `com.termux.permission.RUN_COMMAND`.
5. The app reports that the command request was submitted; it cannot reliably read the final exit code from a separate Termux session. Check Termux output for success/failure.
6. The keystore password is not hardcoded. `apksigner` may prompt for it in the Termux session. Do not put real keystore passwords in source code, GitHub, or command history.
7. A rebuilt APK is signed with your own key. It will not be installable as an update over an app signed by a different key.

## Termux one-time setup

Run these inside Termux:

```sh
termux-setup-storage
mkdir -p ~/.termux
mkdir -p /storage/emulated/0/MT22
touch ~/.termux/termux.properties
grep -q '^allow-external-apps' ~/.termux/termux.properties || \
  printf '\\nallow-external-apps = true\\n' >> ~/.termux/termux.properties
termux-reload-settings
pkg update -y
pkg upgrade -y
pkg install -y apktool openjdk-17 apksigner
```

If a package name is unavailable in your configured Termux repositories, update the Termux app/repositories and check `pkg search apksigner`. Confirm tools with:

```sh
command -v apktool
command -v apksigner
java -version
```

Create a keystore once (choose and remember your own password):

```sh
keytool -genkeypair -v -keystore /storage/emulated/0/MT22/mykey.jks \
  -alias mykey -keyalg RSA -keysize 2048 -validity 10000
```

Protect the keystore and do not share it.

## Android settings

- Android Settings → Apps → Termux → Permissions: allow the storage/files access option offered by your Android version.
- Android Settings → Apps → Special app access → Battery optimization → Termux → Don't optimize (menu wording varies).
- Display over other apps is not required for the RUN_COMMAND service. It may be enabled if you separately want Termux to display above other apps, but this app does not depend on it.
- On first use, grant the toolkit app any requested file/storage access and allow its Termux command permission if Android presents that prompt.

## Build locally

```sh
pip install buildozer
pip install Cython==0.29.33
buildozer android debug
```

## Build with GitHub Actions

1. Create a GitHub repository.
2. Upload `main.py`, `buildozer.spec`, and `.github/workflows/build.yml`, preserving the workflow folder path.
3. Commit/push to the `main` branch, or open Actions and run **Build Android APK** manually.
4. Open the repository's **Actions** tab.
5. Select the successful workflow run.
6. Under **Artifacts**, download `termux-apk-toolkit-debug`.
7. Extract the downloaded ZIP to get the APK.

The workflow produces a debug APK, not a Play Store release.
