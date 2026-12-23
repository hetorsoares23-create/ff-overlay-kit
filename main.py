"""
Control panel UI. Kivy app — runs as the APK. Does not itself draw
over the game; ESP/overlay rendering lives in a separate service
(next milestone). This panel drives the root engine and reports state.
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.togglebutton import ToggleButton
from kivy.core.window import Window
from kivy.clock import Clock

from mod_engine import RootShell, Memory, world_to_screen


class PanelRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = 24
        self.spacing = 16

        self.shell = RootShell()
        self.mem = Memory(self.shell)
        self.state = {
            "esp": False,
            "aimbot": False,
            "xray": False,
            "fly": False,
        }
        self._build_ui()
        Clock.schedule_interval(self._tick, 0.25)

    def _build_ui(self):
        self.status = Label(
            text="[b]Overlay Kit[/b]\nstatus: idle",
            markup=True,
            size_hint_y=0.2,
            font_size="16sp",
        )
        self.add_widget(self.status)

        btn_root = Button(text="Acquire Root", size_hint_y=0.12)
        btn_root.bind(on_release=self._acquire_root)
        self.add_widget(btn_root)

        btn_attach = Button(text="Attach to Game", size_hint_y=0.12)
        btn_attach.bind(on_release=self._attach_game)
        self.add_widget(btn_attach)

        for key, label in [
            ("esp",    "ESP"),
            ("aimbot", "Aimbot"),
            ("xray",   "X-Ray"),
            ("fly",    "Fly"),
        ]:
            tb = ToggleButton(text=label, size_hint_y=0.1)
            tb.bind(on_release=lambda w, k=key: self._toggle(k, w.state))
            self.add_widget(tb)

        self.add_widget(Label(size_hint_y=0.05))

    def _acquire_root(self, *_):
        ok = self.shell.open()
        self.status.text = (
            "[b]Overlay Kit[/b]\nstatus: root ok" if ok
            else "[b]Overlay Kit[/b]\nstatus: root failed"
        )

    def _attach_game(self, *_):
        if not self.shell.proc:
            self.shell.open()
        if self.mem.attach():
            self.status.text = (
                f"[b]Overlay Kit[/b]\n"
                f"attached pid={self.mem.pid} base=0x{self.mem.base:x}"
            )
        else:
            self.status.text = "[b]Overlay Kit[/b]\nattach failed"

    def _toggle(self, key, state):
        self.state[key] = (state == "down")

    def _tick(self, _dt):
        if self.mem.pid:
            alive = self.shell.run(f"test -d /proc/{self.mem.pid} && echo y")
            if "y" not in alive:
                self.mem.pid = None
                self.status.text = "[b]Overlay Kit[/b]\ngame closed"


class OverlayKitApp(App):
    def build(self):
        Window.clearcolor = (0.05, 0.05, 0.05, 1)
        return PanelRoot()


if __name__ == "__main__":
    OverlayKitApp().run()
