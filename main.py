import os
import shlex
import subprocess
from threading import Thread

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label

KV = r"""
<RootUI>:
    orientation: "vertical"
    padding: "12dp"
    spacing: "8dp"

    Label:
        text: "TERMUX APK TOOLKIT"
        size_hint_y: None
        height: "42dp"
        bold: True
        font_size: "20sp"

    Label:
        text: root.status
        size_hint_y: None
        height: "56dp"
        text_size: self.width, None
        halign: "left"
        valign: "middle"

    Label:
        text: "Select an APK from shared storage:"
        size_hint_y: None
        height: "28dp"

    FileChooserListView:
        id: chooser
        path: "/storage/emulated/0"
        filters: ["*.apk"]
        dirselect: False

    Button:
        text: "USE SELECTED APK"
        size_hint_y: None
        height: "48dp"
        on_release: root.select_apk()

    Label:
        text: "Selected: " + root.selected_path
        size_hint_y: None
        height: "52dp"
        text_size: self.width, None
        halign: "left"
        valign: "middle"

    Button:
        text: "DECOMPILE"
        size_hint_y: None
        height: "50dp"
        on_release: root.decompile()

    Button:
        text: "REBUILD & SIGN"
        size_hint_y: None
        height: "50dp"
        on_release: root.rebuild_sign()

    Button:
        text: "OPEN OUTPUT FOLDER"
        size_hint_y: None
        height: "44dp"
        on_release: root.open_output()
"""

class RootUI(BoxLayout):
    status = StringProperty("Ready. Configure Termux before running commands.")
    selected_path = StringProperty("None")
    busy = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._selected = None

    def _set_status(self, message):
        Clock.schedule_once(lambda dt: setattr(self, "status", message), 0)

    def _popup(self, message):
        def show(_dt):
            Popup(title="Termux APK Toolkit",
                  content=Label(text=message),
                  size_hint=(0.88, 0.35)).open()
        Clock.schedule_once(show, 0)

    def select_apk(self):
        chooser = self.ids.chooser
        selection = chooser.selection
        if not selection:
            self._popup("Please select an APK file first.")
            return
        path = os.path.abspath(selection[0])
        if not path.lower().endswith(".apk") or not os.path.isfile(path):
            self._popup("The selected file is not a valid APK path.")
            return
        self._selected = path
        self.selected_path = path
        self.status = "APK selected. Ready."

    def _send_termux(self, script, label):
        if self.busy:
            self._popup("A command is already being submitted.")
            return
        self.busy = True
        self.status = label + ": submitting command to Termux..."

        def worker():
            try:
                # Termux RUN_COMMAND service. The command is sent as a bash script;
                # shlex.quote protects file paths containing spaces or shell characters.
                args_value = "-lc," + script
                cmd = [
                    "/system/bin/am", "startservice",
                    "-n", "com.termux/.app.RunCommandService",
                    "-a", "com.termux.RUN_COMMAND",
                    "--es", "com.termux.RUN_COMMAND_PATH",
                    "/data/data/com.termux/files/usr/bin/bash",
                    "--esa", "com.termux.RUN_COMMAND_ARGUMENTS",
                    args_value,
                    "--es", "com.termux.RUN_COMMAND_WORKDIR",
                    "/storage/emulated/0/MT22",
                    "--ez", "com.termux.RUN_COMMAND_BACKGROUND", "false",
                ]
                result = subprocess.run(
                    cmd, capture_output=True, text=True, timeout=20
                )
                if result.returncode == 0:
                    self._set_status(
                        label + ": request sent. Check the Termux session for "
                        "the actual command result."
                    )
                else:
                    detail = (result.stderr or result.stdout or
                              "Android did not accept the Termux service request.")
                    self._set_status("Termux request failed: " + detail[-500:])
            except subprocess.TimeoutExpired:
                self._set_status("Timed out while contacting Termux.")
            except Exception as exc:
                self._set_status("Error: " + str(exc))
            finally:
                self.busy = False

        Thread(target=worker, daemon=True).start()

    def decompile(self):
        if not self._selected:
            self._popup("Select an APK before pressing Decompile.")
            return
        apk = shlex.quote(self._selected)
        out_dir = shlex.quote("/storage/emulated/0/MT22/decoded")
        script = (
            "mkdir -p /storage/emulated/0/MT22 && "
            "apktool d " + apk + " -o " + out_dir + " -f"
        )
        self._send_termux(script, "Decompile")

    def rebuild_sign(self):
        decoded = "/storage/emulated/0/MT22/decoded"
        key = "/storage/emulated/0/MT22/mykey.jks"
        if not os.path.isdir(decoded):
            self._popup("Decoded project not found. Decompile an authorized APK first.")
            return
        # Signing password is read interactively in the Termux session rather than
        # embedded in the APK or exposed in the command-line arguments.
        script = (
            "set -e; "
            "test -f " + shlex.quote(key) + " || { echo 'Keystore missing: " +
            key + "'; exit 1; }; "
            "apktool b " + shlex.quote(decoded) +
            " -o /storage/emulated/0/MT22/modded-unsigned.apk && "
            "echo 'Enter keystore password when prompted:' && "
            "apksigner sign --ks " + shlex.quote(key) +
            " --out /storage/emulated/0/MT22/signed.apk "
            "/storage/emulated/0/MT22/modded-unsigned.apk && "
            "apksigner verify --verbose /storage/emulated/0/MT22/signed.apk"
        )
        self._send_termux(script, "Rebuild & sign")

    def open_output(self):
        path = "/storage/emulated/0/MT22"
        try:
            subprocess.run(["/system/bin/am", "start", "-a",
                            "android.intent.action.VIEW",
                            "-d", "file://" + path], timeout=5)
        except Exception:
            self._popup("Output folder: " + path)


class TermuxAPKToolkitApp(App):
    def build(self):
        Builder.load_string(KV)
        return RootUI()

if __name__ == "__main__":
    TermuxAPKToolkitApp().run()
