import time
import traceback
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QFrame, QTextEdit, QLineEdit, QProgressBar, QMessageBox, QGridLayout,
    QSpacerItem, QSizePolicy
)
from app.ai.gemini_client import GeminiClient
from app.agents.streaming_agent import StreamingAgent
from app.system.system_monitor import snapshot
from app.system import actions
from app.voice.speech import VoiceOutput, listen_once

STYLE = """
QMainWindow, QWidget { background:#070A12; color:#E8EEFF; font-family:'Segoe UI'; }
QFrame#sidebar { background:#0B1020; border-right:1px solid #202943; }
QFrame#panel { background:#0D1425; border:1px solid #202B46; border-radius:18px; }
QLabel#muted { color:#91A0C4; }
QLabel#brand { color:#F4F6FF; font-size:24px; font-weight:700; letter-spacing:3px; }
QPushButton { background:#111B32; color:#DDE7FF; border:1px solid #26385D; border-radius:10px; padding:10px 14px; }
QPushButton:hover { background:#1B2A4A; border-color:#5D75FF; }
QPushButton#primary { background:#5438C8; border:1px solid #846EFF; font-weight:600; }
QPushButton#danger { background:#351827; border:1px solid #7D345B; }
QLineEdit, QTextEdit { background:#080E1B; color:#EAF0FF; border:1px solid #263452; border-radius:12px; padding:12px; selection-background-color:#604BDA; }
QProgressBar { background:#18233B; border:0; border-radius:5px; height:8px; text-align:center; }
QProgressBar::chunk { background:#6B62F6; border-radius:5px; }
"""

class Worker(QThread):
    chunk = Signal(str)
    done = Signal(str)
    error = Signal(str)
    def __init__(self, mode, prompt, parent_window):
        super().__init__(parent_window)
        self.mode, self.prompt = mode, prompt
        self.parent_window = parent_window
    def run(self):
        try:
            if self.mode == "gemini":
                client = self.parent_window.gemini
                result = client.ask(self.prompt, self.chunk.emit)
            else:
                result = self.parent_window.agent.run(
                    self.prompt, self.chunk.emit,
                    lambda status: self.chunk.emit(f"\\n[{status}]\\n")
                )
            self.done.emit(result or "(No text returned.)")
        except Exception as exc:
            self.error.emit(f"{exc}\\n\\nCheck your .env configuration and internet connection.")

class JarvisWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JARVIS — Personal AI")
        self.resize(1440, 900)
        self.setMinimumSize(1100, 700)
        self.setStyleSheet(STYLE)
        self.gemini = None
        self.agent = StreamingAgent()
        self.voice = VoiceOutput()
        self.worker = None
        self.current_response = ""
        self._build()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_system)
        self.timer.start(1800)
        self.refresh_system()

    def _panel(self):
        frame = QFrame()
        frame.setObjectName("panel")
        return frame

    def _build(self):
        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0,0,0,0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(22,28,18,22)
        brand = QLabel("✦  JARVIS")
        brand.setObjectName("brand")
        side.addWidget(brand)
        sub = QLabel("PERSONAL AI SYSTEM")
        sub.setObjectName("muted")
        side.addWidget(sub)
        side.addSpacing(34)
        for name in ["⌂   Dashboard", "◉   AI Chat", "◎   Agent Workspace", "▦   System Monitor", "⚙   Settings"]:
            b = QPushButton(name)
            b.setMinimumHeight(42)
            side.addWidget(b)
        side.addStretch()
        state = QLabel("●  LOCAL SYSTEM READY")
        state.setStyleSheet("color:#43D9A3; font-size:11px;")
        side.addWidget(state)
        layout.addWidget(sidebar)

        main = QWidget()
        content = QVBoxLayout(main)
        content.setContentsMargins(28,22,28,22)
        content.setSpacing(18)

        top = QHBoxLayout()
        titlebox = QVBoxLayout()
        title = QLabel("Good day. I'm JARVIS.")
        title.setFont(QFont("Segoe UI", 25, QFont.Bold))
        titlebox.addWidget(title)
        hint = QLabel("Your personal intelligence and desktop control center.")
        hint.setObjectName("muted")
        titlebox.addWidget(hint)
        top.addLayout(titlebox)
        top.addStretch()
        self.clock = QLabel()
        self.clock.setObjectName("muted")
        top.addWidget(self.clock)
        content.addLayout(top)

        middle = QHBoxLayout()
        middle.setSpacing(18)

        center = QVBoxLayout()
        voicepanel = self._panel()
        vp = QVBoxLayout(voicepanel)
        vp.setContentsMargins(24,20,24,20)
        vp.addWidget(QLabel("VOICE INTERFACE"))
        self.visual = QLabel("◉")
        self.visual.setAlignment(Qt.AlignCenter)
        self.visual.setMinimumHeight(180)
        self.visual.setStyleSheet("font-size:108px; color:#8B72FF;")
        vp.addWidget(self.visual)
        self.voice_status = QLabel("READY · SAY SOMETHING OR TYPE BELOW")
        self.voice_status.setAlignment(Qt.AlignCenter)
        self.voice_status.setObjectName("muted")
        vp.addWidget(self.voice_status)
        controls = QHBoxLayout()
        self.listen_btn = QPushButton("🎙  Speak")
        self.listen_btn.clicked.connect(self.start_listening)
        self.mute_btn = QPushButton("Mute voice")
        self.mute_btn.setCheckable(True)
        self.mute_btn.toggled.connect(lambda v: setattr(self, "voice_muted", v))
        self.voice_muted = False
        controls.addWidget(self.listen_btn)
        controls.addWidget(self.mute_btn)
        vp.addLayout(controls)
        center.addWidget(voicepanel)

        chatpanel = self._panel()
        cp = QVBoxLayout(chatpanel)
        cp.setContentsMargins(18,16,18,16)
        cp.addWidget(QLabel("CONVERSATION"))
        self.chat = QTextEdit()
        self.chat.setReadOnly(True)
        self.chat.setPlaceholderText("Your conversation with JARVIS will appear here.")
        self.chat.append("<span style='color:#9BAAD0'>JARVIS</span><br>Systems online. Configure your Gemini API key in the .env file to begin.")
        cp.addWidget(self.chat, 1)
        entry = QHBoxLayout()
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText("Ask JARVIS anything…")
        self.prompt.returnPressed.connect(lambda: self.send("gemini"))
        entry.addWidget(self.prompt, 1)
        send = QPushButton("Send")
        send.setObjectName("primary")
        send.clicked.connect(lambda: self.send("gemini"))
        entry.addWidget(send)
        cp.addLayout(entry)
        agentrow = QHBoxLayout()
        agentlabel = QLabel("Long-running task:")
        agentlabel.setObjectName("muted")
        agentrow.addWidget(agentlabel)
        agent = QPushButton("Run with Agent API")
        agent.clicked.connect(lambda: self.send("agent"))
        agentrow.addWidget(agent)
        agentrow.addStretch()
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setObjectName("danger")
        self.stop_btn.clicked.connect(self.stop_task)
        agentrow.addWidget(self.stop_btn)
        cp.addLayout(agentrow)
        center.addWidget(chatpanel, 1)
        middle.addLayout(center, 3)

        right = QVBoxLayout()
        sys_panel = self._panel()
        sp = QVBoxLayout(sys_panel)
        sp.setContentsMargins(18,18,18,18)
        sp.addWidget(QLabel("SYSTEM STATUS"))
        self.metrics = {}
        for key, label in [("cpu","CPU"),("ram","MEMORY"),("storage","STORAGE")]:
            row = QHBoxLayout()
            row.addWidget(QLabel(label))
            value = QLabel("--%")
            value.setObjectName("muted")
            row.addStretch()
            row.addWidget(value)
            sp.addLayout(row)
            bar = QProgressBar()
            bar.setRange(0,100)
            bar.setValue(0)
            bar.setTextVisible(False)
            sp.addWidget(bar)
            self.metrics[key] = (value, bar)
        self.system_extra = QLabel("Loading system information…")
        self.system_extra.setObjectName("muted")
        self.system_extra.setWordWrap(True)
        sp.addWidget(self.system_extra)
        right.addWidget(sys_panel)

        quick = self._panel()
        qp = QVBoxLayout(quick)
        qp.setContentsMargins(18,18,18,18)
        qp.addWidget(QLabel("QUICK ACTIONS"))
        for label, fn in [
            ("Open browser", actions.open_browser),
            ("Open VS Code", actions.open_vscode),
            ("Open Blender", actions.open_blender),
            ("Open terminal", actions.open_terminal),
            ("Take screenshot", self.screenshot),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(lambda checked=False, f=fn, n=label: self.run_action(f,n))
            qp.addWidget(btn)
        right.addWidget(quick)
        right.addStretch()
        middle.addLayout(right, 1)
        content.addLayout(middle, 1)

        footer = QLabel("JARVIS  •  GEMINI INTELLIGENCE  •  LOCAL-FIRST DESKTOP CONTROL")
        footer.setAlignment(Qt.AlignCenter)
        footer.setObjectName("muted")
        content.addWidget(footer)
        layout.addWidget(main, 1)
        self.setCentralWidget(root)
        self.update_clock()

    def update_clock(self):
        self.clock.setText(time.strftime("%a, %d %b %Y   •   %I:%M:%S %p"))

    def refresh_system(self):
        try:
            data = snapshot()
            self.update_clock()
            for key in ("cpu","ram","storage"):
                value, bar = self.metrics[key]
                pct = int(data[key])
                value.setText(f"{pct}%")
                bar.setValue(pct)
            battery = "N/A" if data["battery"] is None else f'{data["battery"]}%'
            mins = data["uptime"] // 60
            self.system_extra.setText(
                f'{data["os"]}\\nBattery: {battery}\\nUptime: {mins//60}h {mins%60}m\\n'
                f'RAM total: {data["total_ram_gb"]} GB\\nFree disk: {data["free_disk_gb"]} GB'
            )
        except Exception as exc:
            self.system_extra.setText(f"Monitor unavailable: {exc}")

    def append_chat(self, who, text):
        safe = str(text).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\\n","<br>")
        color = "#9D8BFF" if who == "JARVIS" else "#5CD9F2"
        self.chat.append(f"<span style='color:{color};font-weight:700'>{who}</span><br>{safe}<br>")

    def send(self, mode):
        prompt = self.prompt.text().strip()
        if not prompt or (self.worker and self.worker.isRunning()):
            return
        self.prompt.clear()
        self.append_chat("YOU", prompt)
        self.current_response = ""
        self.voice_status.setText("THINKING · STREAMING RESPONSE")
        self.visual.setStyleSheet("font-size:108px; color:#43D9F2;")
        self.worker = Worker(mode, prompt, self)
        self.worker.chunk.connect(self.receive_chunk)
        self.worker.done.connect(self.task_done)
        self.worker.error.connect(self.task_error)
        self.worker.start()

    def receive_chunk(self, chunk):
        self.current_response += chunk

    def task_done(self, result):
        output = self.current_response.strip() or result
        self.append_chat("JARVIS", output)
        self.voice_status.setText("READY · RESPONSE COMPLETE")
        self.visual.setStyleSheet("font-size:108px; color:#8B72FF;")
        if not self.voice_muted:
            self.voice.speak(output[:2500])

    def task_error(self, error):
        self.append_chat("SYSTEM", error)
        self.voice_status.setText("READY · CHECK CONFIGURATION")
        self.visual.setStyleSheet("font-size:108px; color:#FF6688;")

    def stop_task(self):
        if self.worker and self.worker.isRunning():
            self.worker.requestInterruption()
            self.append_chat("SYSTEM", "Stop requested. A running HTTP request may finish its current blocking read before stopping.")

    def start_listening(self):
        self.listen_btn.setEnabled(False)
        self.voice_status.setText("LISTENING · SPEAK NOW")
        self.visual.setStyleSheet("font-size:108px; color:#43D9F2;")
        class ListenWorker(QThread):
            result = Signal(str)
            error = Signal(str)
            def run(self):
                try:
                    self.result.emit(listen_once())
                except Exception as exc:
                    self.error.emit(str(exc))
        self.listen_worker = ListenWorker()
        self.listen_worker.result.connect(self.voice_recognized)
        self.listen_worker.error.connect(self.voice_error)
        self.listen_worker.finished.connect(lambda: self.listen_btn.setEnabled(True))
        self.listen_worker.start()

    def voice_recognized(self, text):
        self.prompt.setText(text)
        self.voice_status.setText("VOICE CAPTURED · READY TO SEND")
        self.send("gemini")

    def voice_error(self, error):
        self.voice_status.setText("VOICE INPUT UNAVAILABLE")
        self.append_chat("SYSTEM", f"Voice input error: {error}. Check microphone permissions and install PyAudio if needed.")

    def run_action(self, fn, name):
        try:
            result = fn()
            self.append_chat("SYSTEM", f"{name}: completed" + (f" — {result}" if result else ""))
        except Exception as exc:
            QMessageBox.warning(self, "Action failed", f"{name} could not run:\\n{exc}")

    def screenshot(self):
        path = actions.take_screenshot()
        return path
