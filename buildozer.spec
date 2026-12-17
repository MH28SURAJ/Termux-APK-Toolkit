[app]

title = Termux APK Toolkit
package.name = termuxapktoolkit
package.domain = com.jagguu
source.dir = .
source.include_exts = py,kv,png,jpg,atlas
version = 1.0.0

requirements = python3,kivy,pyjnius
orientation = portrait
fullscreen = 0

android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,com.termux.permission.RUN_COMMAND
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 33
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = False

[buildozer]
log_level = 2
warn_on_root = 1
