[app]
title = Overlay Kit
package.name = ffooverlaykit
package.domain = com.ffoverlay

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt
source.exclude_dirs = bin,.buildozer,tests

version = 0.1.0

requirements = python3,kivy==2.3.0,pyjnius

orientation = landscape
fullscreen = 1

android.permissions = SYSTEM_ALERT_WINDOW,FOREGROUND_SERVICE,WAKE_LOCK

android.api = 33
android.minapi = 24
android.ndk = 25b
android.ndk_api = 24
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
