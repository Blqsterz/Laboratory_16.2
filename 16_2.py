import sys
import os
import json
import PyQt5
from pathlib import Path
from PyQt5 import QtCore, QtGui, QtWidgets
from ui_2 import Ui_Form
from datetime import datetime


pyqt_path = os.path.dirname(PyQt5.__file__)
platform_path = os.path.join(pyqt_path, 'Qt5', 'plugins', 'platforms')
if os.path.exists(platform_path):
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = platform_path


#класс для работы с джсоном
class Notes:
    def __init__(self, path=Path(__file__).parent / "notes.json"):
        self.path = path
        self.notes = []
        self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    self.notes = json.load(f)
            except json.JSONDecodeError:
                self.notes = []
        self.notes.sort(key=lambda x: x.get("updated", ""), reverse=True)

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.notes, f, indent=2, ensure_ascii=False)

    def create(self, title="Без названия", content=""):
        note = {
            "id": datetime.now().isoformat(),
            "title": title,
            "content": content,
            "updated": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        self.notes.insert(0, note)
        self.save()
        return note

    def update(self, note_id, title=None, content=None):
        for note in self.notes:
            if note["id"] == note_id:
                if title is not None: note["title"] = title
                if content is not None: note["content"] = content
                note["updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                self.save()
                return note

    def get(self, note_id):
        return next((n for n in self.notes if n["id"] == note_id), None)

#для интерфейса
class NotesApp(QtWidgets.QWidget):
    def __init__(self):
        super(NotesApp, self).__init__()
        self.ui = Ui_Form()
        self.ui.setupUi(self)
        self.init_UI()
        self.init_logic()

    def init_UI(self):
        self.setWindowTitle('Notes')
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)

        self.ui.title_input.clear()
        self.ui.title_input.setPlaceholderText("Заголовок заметки..")

        self.ui.btn_close.clicked.connect(self.close)
        self.ui.btn_min.clicked.connect(self.showMinimized)
        self.ui.add_btn.clicked.connect(self._create_new)
        self.ui.sidebar.itemClicked.connect(lambda item: self._load_note(item.data(QtCore.Qt.UserRole)))
        self.ui.title_input.textChanged.connect(self._save)
        self.ui.editor.textChanged.connect(self._save)

    def _save(self):
        if not self.current_note_id: return
        self.storage.update(self.current_note_id, self.ui.title_input.text().strip() or "Без названия", self.ui.editor.toPlainText())
        self._refresh_list()

    def init_logic(self):
        self.current_note_id = None
        self.storage = Notes()

        self._refresh_list()
        if self.storage.notes:
            self._load_note(self.storage.notes[0]["id"])

    def _refresh_list(self):
        self.ui.sidebar.clear()
        for note in self.storage.notes:
            item = QtWidgets.QListWidgetItem(note["title"])
            item.setData(QtCore.Qt.UserRole, note["id"])
            self.ui.sidebar.addItem(item)

    def _create_new(self):
        note = self.storage.create()
        self._refresh_list()
        self._load_note(note["id"])
        self.ui.title_input.setFocus()
        self.ui.title_input.selectAll()

    def _load_note(self, note_id):
        note = self.storage.get(note_id)
        if not note:
            return
        self.current_note_id = note_id
        self.ui.title_input.setText(note["title"])
        self.ui.editor.setPlainText(note["content"])

        for i in range(self.ui.sidebar.count()):
            if self.ui.sidebar.item(i).data(QtCore.Qt.UserRole) == note_id:
                self.ui.sidebar.setCurrentItem(self.ui.sidebar.item(i))
                break

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    application = NotesApp()
    application.show()
    sys.exit(app.exec_())