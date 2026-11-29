[app]
title = Spot The UFO
package.name = spotufo
package.domain = org.example
source.dir = .
source.include_exts = py,png
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
android.presplash_color = #03051A
version = 0.1
requirements = python3,kivy==2.3.0
orientation = landscape
fullscreen = 1
android.permissions =
android.api = 33
android.minapi = 21
android.archs = arm64-v8a
android.accept_sdk_license = True
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
