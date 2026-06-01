import os
import sys
from datetime import datetime, timezone

from PyQt6.QtCore import QObject, QPointF, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

try:
    import firebase_admin
    from firebase_admin import credentials, firestore
except ImportError as exc:
    firebase_admin = None
    credentials = None
    firestore = None
    FIREBASE_IMPORT_ERROR = exc
else:
    FIREBASE_IMPORT_ERROR = None


APP_TITLE = "\ud658\uc790 \ud658\uacbd \ubaa8\ub2c8\ud130\ub9c1"
SERVICE_ACCOUNT_FILE = "serviceAccountKey.json"
REFRESH_INTERVAL_MS = 3000
MAX_HISTORY_POINTS = 30
NO_DATA_TEXT = "\ub370\uc774\ud130 \uc5c6\uc74c"
UNAVAILABLE_TEXT = "\uacc4\uc0b0 \ubd88\uac00"
TEMP_UNIT = "\u2103"
HUMID_UNIT = "%"
TEXT = {
    "title": "\ud658\uc790 \ud658\uacbd \ubaa8\ub2c8\ud130\ub9c1",
    "subtitle": "Firestore\uc5d0\uc11c \ud658\uc790\ubcc4 \ud604\uc7ac \uc628\uc2b5\ub3c4\uc640 \uc124\uc815 \uc628\uc2b5\ub3c4\ub97c \uc870\ud68c\ud569\ub2c8\ub2e4.",
    "patient_id": "\ud658\uc790 ID",
    "patient_placeholder": "\ud658\uc790\ub97c \uc120\ud0dd\ud558\uc138\uc694",
    "load_patients": "\ud658\uc790 \ubaa9\ub85d \ubd88\ub7ec\uc624\uae30",
    "monitor_page": "\ubaa8\ub2c8\ud130\ub9c1",
    "manage_patient_page": "\ud658\uc790 \uad00\ub9ac",
    "patient_load_failed": "\ud658\uc790 \ubaa9\ub85d \ubd88\ub7ec\uc624\uae30 \uc2e4\ud328",
    "patient_load_empty": "\ubd88\ub7ec\uc62c \ud658\uc790 \ubb38\uc11c\uac00 \uc5c6\uc2b5\ub2c8\ub2e4.",
    "patient_load_success": "\ud658\uc790 \ubaa9\ub85d\uc744 \ubd88\ub7ec\uc654\uc2b5\ub2c8\ub2e4.",
    "search": "\uc870\ud68c",
    "auto_refresh": "3\ucd08\ub9c8\ub2e4 \uc790\ub3d9 \uc0c8\ub85c\uace0\uce68",
    "realtime_started": "\uc2e4\uc2dc\uac04 \ub370\uc774\ud130 \ubc18\uc601\uc744 \uc2dc\uc791\ud588\uc2b5\ub2c8\ub2e4.",
    "realtime_stopped": "\uc2e4\uc2dc\uac04 \ub370\uc774\ud130 \ubc18\uc601\uc744 \uc911\uc9c0\ud588\uc2b5\ub2c8\ub2e4.",
    "sample": "\uc0d8\ud50c \ub370\uc774\ud130 \ud45c\uc2dc",
    "new_patient_id": "\uc0c8 \ud658\uc790 ID",
    "new_patient_placeholder": "\uc608: patient_002",
    "initial_values": "\ucd08\uae30 \uc628\uc2b5\ub3c4 \uac12",
    "create_patient": "\ud658\uc790 \uc0dd\uc131",
    "create_patient_page": "\uc0c8 \ud658\uc790 \uc0dd\uc131",
    "update_patient": "\ud658\uc790 \uc218\uc815",
    "delete_patient": "\ud658\uc790 \uc0ad\uc81c",
    "edit_patient": "\ud658\uc790 \uc218\uc815/\uc0ad\uc81c",
    "select_manage_patient": "\uad00\ub9ac\ud560 \ud658\uc790",
    "cancel": "\ucde8\uc18c",
    "patient_created": "\ud658\uc790\uac00 \ucd94\uac00\ub418\uc5c8\uc2b5\ub2c8\ub2e4.",
    "patient_updated": "\ud658\uc790 \uc815\ubcf4\uac00 \uc218\uc815\ub418\uc5c8\uc2b5\ub2c8\ub2e4.",
    "patient_deleted": "\ud658\uc790\uac00 \uc0ad\uc81c\ub418\uc5c8\uc2b5\ub2c8\ub2e4.",
    "patient_create_failed": "\ud658\uc790 \ucd94\uac00 \uc2e4\ud328",
    "patient_update_failed": "\ud658\uc790 \uc218\uc815 \uc2e4\ud328",
    "patient_delete_failed": "\ud658\uc790 \uc0ad\uc81c \uc2e4\ud328",
    "patient_id_required": "\ud658\uc790 ID\ub97c \uc785\ub825\ud558\uc138\uc694.",
    "patient_select_required": "\uad00\ub9ac\ud560 \ud658\uc790\ub97c \uc120\ud0dd\ud558\uc138\uc694.",
    "delete_confirm_title": "\ud658\uc790 \uc0ad\uc81c \ud655\uc778",
    "delete_confirm_message": "\uc120\ud0dd\ud55c \ud658\uc790\uc640 \ud658\uacbd \ub370\uc774\ud130\ub97c \uc0ad\uc81c\ud560\uae4c\uc694?",
    "device_placeholder": "\uc608: arduino_uno_01",
    "basic_info": "\uae30\ubcf8 \uc815\ubcf4",
    "environment_values": "\ud658\uacbd \uac12",
    "firebase_status": "Firebase \uc5f0\uacb0 \uc0c1\ud0dc",
    "selected_patient": "\ud604\uc7ac \uc870\ud68c \ud658\uc790",
    "last_status": "\ub9c8\uc9c0\ub9c9 \uc870\ud68c \uc0c1\ud0dc",
    "checking_firebase": "Firebase \uc0c1\ud0dc \ud655\uc778 \uc911",
    "current_patient_none": "\uc870\ud68c \uc911\uc778 \ud658\uc790 ID: \uc5c6\uc74c",
    "waiting": "\ub300\uae30 \uc911",
    "current_temp": "\ud604\uc7ac \uc628\ub3c4",
    "current_humid": "\ud604\uc7ac \uc2b5\ub3c4",
    "target_temp": "\uc124\uc815 \uc628\ub3c4",
    "target_humid": "\uc124\uc815 \uc2b5\ub3c4",
    "temp_diff": "\uc628\ub3c4 \ucc28\uc774",
    "humid_diff": "\uc2b5\ub3c4 \ucc28\uc774",
    "device_id": "\ub514\ubc14\uc774\uc2a4 ID",
    "updated_at": "\ub9c8\uc9c0\ub9c9 \uc5c5\ub370\uc774\ud2b8",
    "graph": "\uc628\uc2b5\ub3c4 \ubcc0\ud654 \uadf8\ub798\ud504",
    "temp_graph": "\uc628\ub3c4",
    "humid_graph": "\uc2b5\ub3c4",
    "current": "\ud604\uc7ac",
    "target": "\uc124\uc815",
    "graph_empty": "\uc870\ud68c\ub41c \ub370\uc774\ud130\uac00 \uc788\uc73c\uba74 \uadf8\ub798\ud504\uac00 \ud45c\uc2dc\ub429\ub2c8\ub2e4.",
    "log": "\ub85c\uadf8",
    "firebase_failed": "Firebase \uc5f0\uacb0 \uc2e4\ud328",
    "firebase_connected": "Firebase \uc5f0\uacb0\ub428",
    "firebase_initialized": "Firebase \ucd08\uae30\ud654 \uc131\uacf5",
    "firebase_init_failed": "Firebase \ucd08\uae30\ud654 \uc2e4\ud328",
    "enter_patient": "\ud658\uc790 ID\ub97c \uc120\ud0dd\ud558\uc138\uc694.",
    "firebase_required": "Firebase \uc5f0\uacb0\uc774 \ud544\uc694\ud569\ub2c8\ub2e4.",
    "doc_missing": "Firestore \ubb38\uc11c\uac00 \uc5c6\uc2b5\ub2c8\ub2e4.",
    "query_failed": "Firestore \uc870\ud68c \uc2e4\ud328",
    "sample_displayed": "\uc0d8\ud50c \ub370\uc774\ud130\ub97c \ud654\uba74\uc5d0 \ud45c\uc2dc\ud588\uc2b5\ub2c8\ub2e4.",
    "auto_started": "\uc790\ub3d9 \uc0c8\ub85c\uace0\uce68\uc744 \uc2dc\uc791\ud588\uc2b5\ub2c8\ub2e4.",
    "auto_stopped": "\uc790\ub3d9 \uc0c8\ub85c\uace0\uce68\uc744 \uc911\uc9c0\ud588\uc2b5\ub2c8\ub2e4.",
    "both_warning": "\uc628\ub3c4 \ubc0f \uc2b5\ub3c4 \uc870\uc808 \ud544\uc694",
    "temp_warning": "\uc628\ub3c4 \uc870\uc808 \ud544\uc694",
    "humid_warning": "\uc2b5\ub3c4 \uc870\uc808 \ud544\uc694",
    "normal": "\uc815\uc0c1 \ubc94\uc704",
}


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def format_number(value, unit):
    if not is_number(value):
        return NO_DATA_TEXT
    return f"{float(value):.1f} {unit}"


def format_difference(value, unit):
    if not is_number(value):
        return UNAVAILABLE_TEXT
    return f"{float(value):+.1f} {unit}"


def format_timestamp(value):
    if value is None:
        return NO_DATA_TEXT

    if hasattr(value, "to_datetime"):
        try:
            value = value.to_datetime()
        except Exception:
            return str(value) or NO_DATA_TEXT

    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")

    if isinstance(value, str):
        return value if value.strip() else NO_DATA_TEXT

    return str(value) if str(value).strip() else NO_DATA_TEXT


def format_graph_timestamp(value):
    if value is None:
        return NO_DATA_TEXT
    if hasattr(value, "to_datetime"):
        try:
            value = value.to_datetime()
        except Exception:
            return str(value) or NO_DATA_TEXT
    if isinstance(value, datetime):
        return value.strftime("%H:%M:%S")
    text = str(value).strip()
    return text if text else NO_DATA_TEXT


def app_base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def service_account_path():
    exe_side_path = os.path.join(app_base_dir(), SERVICE_ACCOUNT_FILE)
    if os.path.exists(exe_side_path):
        return exe_side_path

    bundle_dir = getattr(sys, "_MEIPASS", None)
    if bundle_dir:
        bundled_path = os.path.join(bundle_dir, SERVICE_ACCOUNT_FILE)
        if os.path.exists(bundled_path):
            return bundled_path

    return exe_side_path


class TrendGraph(QWidget):
    def __init__(self, title, unit, current_color, target_color):
        super().__init__()
        self.title = title
        self.unit = unit
        self.current_color = QColor(current_color)
        self.target_color = QColor(target_color)
        self.points = []
        self.selected_index = None
        self.setMouseTracking(True)
        self.setMinimumHeight(180)

    def set_points(self, points):
        self.points = points
        if self.selected_index is not None and self.selected_index >= len(self.points):
            self.selected_index = None
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#FFFFFF"))

        plot_rect = self._plot_rect()
        self._draw_title(painter)
        self._draw_legend(painter)
        self._draw_axes(painter, plot_rect)

        if not self.points:
            painter.setPen(QPen(QColor("#827A91")))
            painter.drawText(plot_rect, Qt.AlignmentFlag.AlignCenter, TEXT["graph_empty"])
            return

        values = []
        for item in self.points:
            if is_number(item.get("current")):
                values.append(float(item["current"]))
            if is_number(item.get("target")):
                values.append(float(item["target"]))

        if not values:
            painter.setPen(QPen(QColor("#827A91")))
            painter.drawText(plot_rect, Qt.AlignmentFlag.AlignCenter, NO_DATA_TEXT)
            return

        min_value, max_value = self._value_bounds()

        self._draw_y_labels(painter, plot_rect, min_value, max_value)
        self._draw_line(painter, plot_rect, min_value, max_value, "target", self.target_color)
        self._draw_line(painter, plot_rect, min_value, max_value, "current", self.current_color)
        self._draw_selected_point(painter, plot_rect, min_value, max_value)

    def mousePressEvent(self, event):
        self._select_nearest_point(event.position())

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._select_nearest_point(event.position())

    def _select_nearest_point(self, position):
        if not self.points:
            self._clear_selection()
            return

        plot_rect = self._plot_rect()
        if not plot_rect.contains(position):
            self._clear_selection()
            return

        total = max(1, len(self.points) - 1)
        ratio = (position.x() - plot_rect.left()) / plot_rect.width()
        index = round(ratio * total)
        self.selected_index = max(0, min(len(self.points) - 1, index))
        self.update()

    def _clear_selection(self):
        if self.selected_index is not None:
            self.selected_index = None
            self.update()

    def _plot_rect(self):
        return QRectF(44, 28, max(10, self.width() - 62), max(10, self.height() - 58))

    def _value_bounds(self):
        values = []
        for item in self.points:
            if is_number(item.get("current")):
                values.append(float(item["current"]))
            if is_number(item.get("target")):
                values.append(float(item["target"]))

        if not values:
            return 0.0, 1.0

        min_value = min(values)
        max_value = max(values)
        if min_value == max_value:
            return min_value - 1.0, max_value + 1.0

        padding = (max_value - min_value) * 0.15
        return min_value - padding, max_value + padding

    def _draw_title(self, painter):
        painter.setPen(QPen(QColor("#17151F")))
        painter.drawText(12, 18, self.title)

    def _draw_legend(self, painter):
        current_text = f"{TEXT['current']} {self.unit}"
        target_text = f"{TEXT['target']} {self.unit}"
        x = max(120, self.width() - 170)
        self._legend_item(painter, x, 14, self.current_color, current_text)
        self._legend_item(painter, x + 78, 14, self.target_color, target_text)

    def _legend_item(self, painter, x, y, color, text):
        painter.setPen(QPen(color, 3))
        painter.drawLine(x, y - 4, x + 18, y - 4)
        painter.setPen(QPen(QColor("#585163")))
        painter.drawText(x + 24, y, text)

    def _draw_axes(self, painter, plot_rect):
        painter.setPen(QPen(QColor("#ECE7F5"), 1))
        for index in range(5):
            y = plot_rect.top() + (plot_rect.height() * index / 4)
            painter.drawLine(QPointF(plot_rect.left(), y), QPointF(plot_rect.right(), y))
        painter.setPen(QPen(QColor("#D8D2E6"), 1))
        painter.drawRect(plot_rect)

    def _draw_y_labels(self, painter, plot_rect, min_value, max_value):
        painter.setPen(QPen(QColor("#827A91")))
        for index in range(3):
            ratio = index / 2
            value = max_value - ((max_value - min_value) * ratio)
            y = plot_rect.top() + (plot_rect.height() * ratio) + 4
            painter.drawText(4, int(y), f"{value:.1f}")

    def _draw_line(self, painter, plot_rect, min_value, max_value, key, color):
        valid_points = []
        total = max(1, len(self.points) - 1)

        for index, item in enumerate(self.points):
            value = item.get(key)
            if not is_number(value):
                continue
            x = plot_rect.left() + (plot_rect.width() * index / total)
            y_ratio = (float(value) - min_value) / (max_value - min_value)
            y = plot_rect.bottom() - (plot_rect.height() * y_ratio)
            valid_points.append(QPointF(x, y))

        if len(valid_points) < 2:
            return

        painter.setPen(QPen(color, 3))
        for index in range(1, len(valid_points)):
            painter.drawLine(valid_points[index - 1], valid_points[index])

    def _draw_selected_point(self, painter, plot_rect, min_value, max_value):
        if self.selected_index is None or self.selected_index >= len(self.points):
            return

        item = self.points[self.selected_index]
        total = max(1, len(self.points) - 1)
        x = plot_rect.left() + (plot_rect.width() * self.selected_index / total)

        painter.setPen(QPen(QColor("#6F6878"), 1))
        painter.drawLine(QPointF(x, plot_rect.top()), QPointF(x, plot_rect.bottom()))

        marker_values = []
        for key, color in (("current", self.current_color), ("target", self.target_color)):
            value = item.get(key)
            if not is_number(value):
                continue
            y_ratio = (float(value) - min_value) / (max_value - min_value)
            y = plot_rect.bottom() - (plot_rect.height() * y_ratio)
            marker_values.append((key, float(value), QPointF(x, y), color))

        for key, value, point, color in marker_values:
            painter.setPen(QPen(QColor("#FFFFFF"), 5))
            painter.drawPoint(point)
            painter.setPen(QPen(color, 8))
            painter.drawPoint(point)

        current_text = self._selected_value_text(item.get("current"))
        target_text = self._selected_value_text(item.get("target"))
        timestamp_text = format_graph_timestamp(item.get("time"))
        label = f"{timestamp_text}  {TEXT['current']}: {current_text}  {TEXT['target']}: {target_text}"
        box_width = min(max(240, len(label) * 7), int(plot_rect.width()))
        box_height = 28
        box_x = min(max(plot_rect.left(), x - box_width / 2), plot_rect.right() - box_width)
        box_y = plot_rect.top() + 8
        box = QRectF(box_x, box_y, box_width, box_height)

        painter.setPen(QPen(QColor("#D8D2E6"), 1))
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawRoundedRect(box, 10, 10)
        painter.setPen(QPen(QColor("#17151F")))
        painter.drawText(box.adjusted(10, 0, -10, 0), Qt.AlignmentFlag.AlignVCenter, label)

    def _selected_value_text(self, value):
        if not is_number(value):
            return NO_DATA_TEXT
        return f"{float(value):.1f} {self.unit}"


class FirestoreSignals(QObject):
    main_data_changed = pyqtSignal(dict)
    history_changed = pyqtSignal(list)
    listener_error = pyqtSignal(str)


class PatientEnvironmentMonitor(QWidget):
    def __init__(self):
        super().__init__()
        self.db = None
        self.current_patient_id = ""
        self.value_labels = {}
        self.history = []
        self.patient_ids = []
        self.main_watch = None
        self.history_watch = None
        self.signals = FirestoreSignals()

        self.timer = QTimer(self)
        self.timer.setInterval(REFRESH_INTERVAL_MS)
        self.timer.timeout.connect(self.refresh_from_firestore)

        self.setWindowTitle(APP_TITLE)
        self.resize(1120, 860)
        self.setMinimumSize(900, 720)

        self._build_ui()
        self._apply_styles()
        self._connect_signals()
        self._initialize_firebase()
        self._show_empty_values()

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(28, 24, 28, 24)
        root_layout.setSpacing(18)
        root_layout.addLayout(self._build_navigation())

        self.stack = QStackedWidget()
        self.monitor_page = self._build_monitor_page()
        self.manage_patient_page = self._build_manage_patient_page()
        self.stack.addWidget(self.monitor_page)
        self.stack.addWidget(self.manage_patient_page)
        root_layout.addWidget(self.stack, 1)

    def _build_navigation(self):
        layout = QHBoxLayout()
        layout.setSpacing(8)
        self.monitor_page_button = QPushButton(TEXT["monitor_page"])
        self.monitor_page_button.setObjectName("PrimaryButton")
        self.manage_patient_page_button = QPushButton(TEXT["manage_patient_page"])
        layout.addStretch(1)
        layout.addWidget(self.monitor_page_button)
        layout.addWidget(self.manage_patient_page_button)
        return layout

    def _build_monitor_page(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        page = QWidget()
        scroll.setWidget(page)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)
        layout.addWidget(self._build_input_panel())
        layout.addWidget(self._build_status_panel())
        layout.addWidget(self._build_data_panel())
        layout.addWidget(self._build_graph_panel())
        layout.addWidget(self._build_log_panel())
        layout.addStretch(1)
        return scroll

    def _build_input_panel(self):
        frame = self._card_frame()
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        patient_label = QLabel(TEXT["patient_id"])
        self.patient_selector = QComboBox()
        self.patient_selector.addItem(TEXT["patient_placeholder"], "")

        self.search_button = QPushButton(TEXT["search"])
        self.search_button.setObjectName("PrimaryButton")
        self.load_patients_button = QPushButton(TEXT["load_patients"])
        self.auto_refresh_check = QCheckBox(TEXT["auto_refresh"])
        self.sample_button = QPushButton(TEXT["sample"])

        layout.addWidget(patient_label)
        layout.addWidget(self.patient_selector, 1)
        layout.addWidget(self.load_patients_button)
        layout.addWidget(self.search_button)
        layout.addWidget(self.auto_refresh_check)
        layout.addWidget(self.sample_button)
        return frame

    def _build_status_panel(self):
        frame = self._card_frame()
        layout = QGridLayout(frame)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setHorizontalSpacing(18)
        layout.setVerticalSpacing(8)

        self.firebase_status_label = QLabel(TEXT["checking_firebase"])
        self.patient_status_label = QLabel(TEXT["current_patient_none"])
        self.last_status_label = QLabel(TEXT["waiting"])

        layout.addWidget(QLabel(TEXT["firebase_status"]), 0, 0)
        layout.addWidget(self.firebase_status_label, 0, 1)
        layout.addWidget(QLabel(TEXT["selected_patient"]), 1, 0)
        layout.addWidget(self.patient_status_label, 1, 1)
        layout.addWidget(QLabel(TEXT["last_status"]), 2, 0)
        layout.addWidget(self.last_status_label, 2, 1)
        layout.setColumnStretch(1, 1)
        return frame

    def _build_data_panel(self):
        frame = self._card_frame()
        frame.setMinimumHeight(210)
        layout = QGridLayout(frame)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setHorizontalSpacing(14)
        layout.setVerticalSpacing(14)

        items = [
            ("currentTemp", TEXT["current_temp"]),
            ("currentHumid", TEXT["current_humid"]),
            ("targetTemp", TEXT["target_temp"]),
            ("targetHumid", TEXT["target_humid"]),
            ("tempDiff", TEXT["temp_diff"]),
            ("humidDiff", TEXT["humid_diff"]),
            ("deviceId", TEXT["device_id"]),
            ("updatedAt", TEXT["updated_at"]),
        ]

        for index, (key, label_text) in enumerate(items):
            item = QFrame()
            item.setObjectName("DataCard")
            item.setMinimumHeight(82)
            item_layout = QVBoxLayout(item)
            item_layout.setContentsMargins(18, 14, 18, 14)
            item_layout.setSpacing(8)

            label = QLabel(label_text)
            label.setObjectName("DataTitle")
            value = QLabel(NO_DATA_TEXT)
            value.setObjectName("DataValue")
            value.setWordWrap(True)
            value.setMinimumHeight(28)
            value.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)

            item_layout.addWidget(label)
            item_layout.addWidget(value, 1)
            self.value_labels[key] = value

            layout.addWidget(item, index // 4, index % 4)

        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 1)
        layout.setColumnStretch(2, 1)
        layout.setColumnStretch(3, 1)
        layout.setRowMinimumHeight(0, 82)
        layout.setRowMinimumHeight(1, 82)
        return frame

    def _build_log_panel(self):
        frame = self._card_frame()
        frame.setMinimumHeight(140)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        label = QLabel(TEXT["log"])
        label.setObjectName("SectionLabel")
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setFixedHeight(72)

        layout.addWidget(label)
        layout.addWidget(self.log_output)
        return frame

    def _build_graph_panel(self):
        frame = self._card_frame()
        frame.setMinimumHeight(260)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 16, 20, 18)
        layout.setSpacing(12)

        label = QLabel(TEXT["graph"])
        label.setObjectName("SectionLabel")

        graph_layout = QHBoxLayout()
        graph_layout.setSpacing(12)
        self.temp_graph = TrendGraph(TEXT["temp_graph"], TEMP_UNIT, "#DC2626", "#F59E0B")
        self.humid_graph = TrendGraph(TEXT["humid_graph"], HUMID_UNIT, "#2563EB", "#14B8A6")
        graph_layout.addWidget(self.temp_graph)
        graph_layout.addWidget(self.humid_graph)

        layout.addWidget(label)
        layout.addLayout(graph_layout)
        return frame

    def _build_manage_patient_page(self):
        page = QWidget()
        root_layout = QVBoxLayout(page)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(14)

        frame = self._card_frame()
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        section_label = QLabel(TEXT["manage_patient_page"])
        section_label.setObjectName("SectionLabel")

        self.manage_patient_selector = QComboBox()
        self.manage_patient_selector.addItem(TEXT["patient_placeholder"], "")
        self.manage_patient_id_input = QLineEdit()
        self.manage_patient_id_input.setPlaceholderText(TEXT["new_patient_placeholder"])
        self.manage_device_id_input = QLineEdit()
        self.manage_device_id_input.setPlaceholderText(TEXT["device_placeholder"])
        self.manage_current_temp_input = self._temperature_spinbox(24.0)
        self.manage_current_humid_input = self._humidity_spinbox(48.0)
        self.manage_target_temp_input = self._temperature_spinbox(25.0)
        self.manage_target_humid_input = self._humidity_spinbox(50.0)

        self.create_patient_id_input = QLineEdit()
        self.create_patient_id_input.setPlaceholderText(TEXT["new_patient_placeholder"])
        self.create_device_id_input = QLineEdit()
        self.create_device_id_input.setPlaceholderText(TEXT["device_placeholder"])
        self.create_current_temp_input = self._temperature_spinbox(24.0)
        self.create_current_humid_input = self._humidity_spinbox(48.0)
        self.create_target_temp_input = self._temperature_spinbox(25.0)
        self.create_target_humid_input = self._humidity_spinbox(50.0)

        self.create_patient_button = QPushButton(TEXT["create_patient"])
        self.create_patient_button.setObjectName("PrimaryButton")
        self.update_patient_button = QPushButton(TEXT["update_patient"])
        self.delete_patient_button = QPushButton(TEXT["delete_patient"])
        self.cancel_manage_patient_button = QPushButton(TEXT["cancel"])
        self.edit_patient_tab_button = QPushButton(TEXT["edit_patient"])
        self.edit_patient_tab_button.setObjectName("PrimaryButton")
        self.create_patient_tab_button = QPushButton(TEXT["create_patient_page"])

        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(10)
        mode_layout.addWidget(self.edit_patient_tab_button)
        mode_layout.addWidget(self.create_patient_tab_button)
        mode_layout.addStretch(1)

        edit_widget = QWidget()
        edit_layout = QVBoxLayout(edit_widget)
        edit_layout.setContentsMargins(0, 0, 0, 0)
        edit_layout.setSpacing(18)

        basic_grid = QGridLayout()
        basic_grid.setHorizontalSpacing(14)
        basic_grid.setVerticalSpacing(10)
        basic_label = QLabel(TEXT["basic_info"])
        basic_label.setObjectName("FormSectionLabel")
        basic_grid.addWidget(basic_label, 0, 0, 1, 2)
        basic_grid.addWidget(QLabel(TEXT["select_manage_patient"]), 1, 0)
        basic_grid.addWidget(self.manage_patient_selector, 1, 1)
        basic_grid.addWidget(QLabel(TEXT["new_patient_id"]), 2, 0)
        basic_grid.addWidget(self.manage_patient_id_input, 2, 1)
        basic_grid.addWidget(QLabel(TEXT["device_id"]), 3, 0)
        basic_grid.addWidget(self.manage_device_id_input, 3, 1)
        basic_grid.setColumnStretch(1, 1)

        environment_grid = QGridLayout()
        environment_grid.setHorizontalSpacing(14)
        environment_grid.setVerticalSpacing(10)
        environment_label = QLabel(TEXT["environment_values"])
        environment_label.setObjectName("FormSectionLabel")
        environment_grid.addWidget(environment_label, 0, 0, 1, 4)
        environment_grid.addWidget(QLabel(TEXT["current_temp"]), 1, 0)
        environment_grid.addWidget(self.manage_current_temp_input, 1, 1)
        environment_grid.addWidget(QLabel(TEXT["current_humid"]), 1, 2)
        environment_grid.addWidget(self.manage_current_humid_input, 1, 3)
        environment_grid.addWidget(QLabel(TEXT["target_temp"]), 2, 0)
        environment_grid.addWidget(self.manage_target_temp_input, 2, 1)
        environment_grid.addWidget(QLabel(TEXT["target_humid"]), 2, 2)
        environment_grid.addWidget(self.manage_target_humid_input, 2, 3)
        environment_grid.setColumnStretch(1, 1)
        environment_grid.setColumnStretch(3, 1)

        action_layout = QHBoxLayout()
        action_layout.setSpacing(12)
        action_layout.addWidget(self.cancel_manage_patient_button)
        action_layout.addStretch(1)
        action_layout.addWidget(self.delete_patient_button)
        action_layout.addWidget(self.update_patient_button)

        edit_layout.addLayout(basic_grid)
        edit_layout.addLayout(environment_grid)
        edit_layout.addLayout(action_layout)

        self.manage_mode_stack = QStackedWidget()
        self.manage_mode_stack.addWidget(edit_widget)
        self.manage_mode_stack.addWidget(self._build_create_patient_form())

        layout.addWidget(section_label)
        layout.addLayout(mode_layout)
        layout.addWidget(self.manage_mode_stack)

        root_layout.addWidget(frame)
        root_layout.addStretch(1)
        return page

    def _temperature_spinbox(self, value):
        spinbox = QDoubleSpinBox()
        spinbox.setRange(-30.0, 60.0)
        spinbox.setDecimals(1)
        spinbox.setSingleStep(0.5)
        spinbox.setSuffix(f" {TEMP_UNIT}")
        spinbox.setValue(value)
        return spinbox

    def _humidity_spinbox(self, value):
        spinbox = QDoubleSpinBox()
        spinbox.setRange(0.0, 100.0)
        spinbox.setDecimals(1)
        spinbox.setSingleStep(1.0)
        spinbox.setSuffix(f" {HUMID_UNIT}")
        spinbox.setValue(value)
        return spinbox

    def _build_create_patient_form(self):
        frame = QWidget()
        layout = QGridLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setHorizontalSpacing(14)
        layout.setVerticalSpacing(14)

        title = QLabel(TEXT["create_patient_page"])
        title.setObjectName("FormSectionLabel")

        layout.addWidget(title, 0, 0, 1, 4)
        layout.addWidget(QLabel(TEXT["new_patient_id"]), 1, 0)
        layout.addWidget(self.create_patient_id_input, 1, 1, 1, 3)
        layout.addWidget(QLabel(TEXT["device_id"]), 2, 0)
        layout.addWidget(self.create_device_id_input, 2, 1, 1, 3)
        layout.addWidget(QLabel(TEXT["current_temp"]), 3, 0)
        layout.addWidget(self.create_current_temp_input, 3, 1)
        layout.addWidget(QLabel(TEXT["current_humid"]), 3, 2)
        layout.addWidget(self.create_current_humid_input, 3, 3)
        layout.addWidget(QLabel(TEXT["target_temp"]), 4, 0)
        layout.addWidget(self.create_target_temp_input, 4, 1)
        layout.addWidget(QLabel(TEXT["target_humid"]), 4, 2)
        layout.addWidget(self.create_target_humid_input, 4, 3)
        layout.addWidget(self.create_patient_button, 5, 2, 1, 2)
        layout.setColumnStretch(1, 1)
        layout.setColumnStretch(3, 1)
        return frame

    def _card_frame(self):
        frame = QFrame()
        frame.setObjectName("CardFrame")
        return frame

    def _apply_styles(self):
        self.setStyleSheet(
            """
            QWidget {
                background: #F7F8FC;
                color: #17151F;
                font-family: "Segoe UI", "Malgun Gothic", Arial, sans-serif;
                font-size: 13px;
            }
            QLabel {
                background: transparent;
            }
            #TitleLabel {
                font-size: 28px;
                font-weight: 700;
                color: #17151F;
            }
            #SubtitleLabel {
                color: #726C80;
                font-size: 13px;
            }
            #CardFrame {
                background: #FFFFFF;
                border: 1px solid #E2E0E8;
                border-radius: 22px;
            }
            QLineEdit, QComboBox, QDoubleSpinBox {
                background: #FFFFFF;
                border: 1px solid #6F6878;
                border-radius: 16px;
                padding: 10px 14px;
                min-height: 24px;
            }
            QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
                width: 0px;
                border: none;
            }
            QDoubleSpinBox::up-arrow, QDoubleSpinBox::down-arrow {
                image: none;
                width: 0px;
                height: 0px;
            }
            QComboBox {
                padding-right: 14px;
                selection-background-color: #F0E9FA;
                selection-color: #17151F;
            }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 0px;
                border: none;
                background: transparent;
            }
            QComboBox::down-arrow {
                image: none;
                width: 0px;
                height: 0px;
                border: none;
            }
            QComboBox QAbstractItemView {
                background: #FFFFFF;
                border: 1px solid #D8D2E6;
                border-radius: 14px;
                padding: 6px;
                outline: none;
                selection-background-color: #F0E9FA;
                selection-color: #6D55B3;
            }
            QComboBox QAbstractItemView::item {
                min-height: 30px;
                padding: 8px 12px;
                border-radius: 10px;
            }
            QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {
                border: 2px solid #6D55B3;
            }
            QPushButton {
                background: #FFFFFF;
                border: 1px solid #6F6878;
                border-radius: 16px;
                padding: 10px 18px;
                color: #6D55B3;
                font-weight: 700;
                min-height: 24px;
            }
            QPushButton:hover {
                background: #F0E9FA;
            }
            #PrimaryButton {
                background: #6D55B3;
                border-color: #6D55B3;
                color: #FFFFFF;
                font-weight: 600;
            }
            #PrimaryButton:hover {
                background: #5D49A2;
            }
            QCheckBox {
                spacing: 8px;
                color: #585163;
            }
            #DataCard {
                background: #FFFFFF;
                border: 1px solid #E2E0E8;
                border-radius: 22px;
            }
            #InnerCard {
                background: #FAFAFD;
                border: 1px solid #E2E0E8;
                border-radius: 18px;
            }
            #DataTitle {
                color: #827A91;
                font-size: 12px;
                font-weight: 600;
            }
            #DataValue {
                color: #17151F;
                font-size: 20px;
                font-weight: 700;
            }
            #SectionLabel {
                color: #17151F;
                font-size: 18px;
                font-weight: 700;
            }
            #FormSectionLabel {
                color: #6D55B3;
                font-size: 13px;
                font-weight: 700;
                padding-top: 4px;
                padding-bottom: 2px;
            }
            QTextEdit {
                background: #FAFAFD;
                border: 1px solid #E2E0E8;
                border-radius: 14px;
                padding: 10px;
            }
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: #F7F8FC;
                width: 10px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #D9C9F2;
                border-radius: 5px;
                min-height: 28px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            """
        )

    def _connect_signals(self):
        self.monitor_page_button.clicked.connect(self.show_monitor_page)
        self.manage_patient_page_button.clicked.connect(self.show_manage_patient_page)
        self.search_button.clicked.connect(self.refresh_from_firestore)
        self.load_patients_button.clicked.connect(self.load_patient_ids)
        self.sample_button.clicked.connect(self.show_sample_data)
        self.auto_refresh_check.toggled.connect(self.toggle_auto_refresh)
        self.patient_selector.currentIndexChanged.connect(self._patient_selection_changed)
        self.manage_patient_selector.currentIndexChanged.connect(self._manage_patient_selection_changed)
        self.edit_patient_tab_button.clicked.connect(self.show_edit_patient_form)
        self.create_patient_tab_button.clicked.connect(self.show_create_patient_form)
        self.create_patient_button.clicked.connect(self.create_patient)
        self.update_patient_button.clicked.connect(self.update_patient)
        self.delete_patient_button.clicked.connect(self.delete_patient)
        self.cancel_manage_patient_button.clicked.connect(self.show_monitor_page)
        self.signals.main_data_changed.connect(self._handle_realtime_main_data)
        self.signals.history_changed.connect(self._handle_realtime_history)
        self.signals.listener_error.connect(self._handle_realtime_error)

    def show_monitor_page(self):
        self.stack.setCurrentWidget(self.monitor_page)
        self.monitor_page_button.setObjectName("PrimaryButton")
        self.manage_patient_page_button.setObjectName("")
        self.monitor_page_button.style().unpolish(self.monitor_page_button)
        self.monitor_page_button.style().polish(self.monitor_page_button)
        self.manage_patient_page_button.style().unpolish(self.manage_patient_page_button)
        self.manage_patient_page_button.style().polish(self.manage_patient_page_button)

    def show_manage_patient_page(self):
        self.stack.setCurrentWidget(self.manage_patient_page)
        self.monitor_page_button.setObjectName("")
        self.manage_patient_page_button.setObjectName("PrimaryButton")
        self.monitor_page_button.style().unpolish(self.monitor_page_button)
        self.monitor_page_button.style().polish(self.monitor_page_button)
        self.manage_patient_page_button.style().unpolish(self.manage_patient_page_button)
        self.manage_patient_page_button.style().polish(self.manage_patient_page_button)

    def show_edit_patient_form(self):
        self.manage_mode_stack.setCurrentIndex(0)
        self._set_mode_button_active(self.edit_patient_tab_button, True)
        self._set_mode_button_active(self.create_patient_tab_button, False)

    def show_create_patient_form(self):
        self.manage_mode_stack.setCurrentIndex(1)
        self._set_mode_button_active(self.edit_patient_tab_button, False)
        self._set_mode_button_active(self.create_patient_tab_button, True)

    def _set_mode_button_active(self, button, is_active):
        button.setObjectName("PrimaryButton" if is_active else "")
        button.style().unpolish(button)
        button.style().polish(button)

    def _initialize_firebase(self):
        if FIREBASE_IMPORT_ERROR is not None:
            self._set_firebase_status(TEXT["firebase_failed"], is_error=True)
            self._log(f"firebase-admin \ubaa8\ub4c8\uc744 \ubd88\ub7ec\uc62c \uc218 \uc5c6\uc2b5\ub2c8\ub2e4: {FIREBASE_IMPORT_ERROR}")
            return

        key_path = service_account_path()
        if not os.path.exists(key_path):
            self._set_firebase_status(TEXT["firebase_failed"], is_error=True)
            self._set_last_status(f"{SERVICE_ACCOUNT_FILE} \ud30c\uc77c\uc744 \ucc3e\uc744 \uc218 \uc5c6\uc2b5\ub2c8\ub2e4.", is_error=True)
            self._log(f"{SERVICE_ACCOUNT_FILE} \ud30c\uc77c\uc744 \ucc3e\uc744 \uc218 \uc5c6\uc2b5\ub2c8\ub2e4. \uc0d8\ud50c \ub370\uc774\ud130\ub294 \uc0ac\uc6a9\ud560 \uc218 \uc788\uc2b5\ub2c8\ub2e4.")
            return

        try:
            if not firebase_admin._apps:
                cred = credentials.Certificate(key_path)
                firebase_admin.initialize_app(cred)
            self.db = firestore.client()
            self._set_firebase_status(TEXT["firebase_connected"], is_error=False)
            self._set_last_status(TEXT["firebase_initialized"], is_error=False)
            self._log(TEXT["firebase_initialized"])
            self.load_patient_ids()
        except Exception as exc:
            self.db = None
            self._set_firebase_status(TEXT["firebase_failed"], is_error=True)
            self._set_last_status(TEXT["firebase_init_failed"], is_error=True)
            self._log(f"{TEXT['firebase_init_failed']}: {exc}")

    def load_patient_ids(self):
        if self.db is None:
            self._set_last_status(TEXT["firebase_required"], is_error=True)
            self._log("Firestore \ud074\ub77c\uc774\uc5b8\ud2b8\uac00 \uc5c6\uc5b4 \ud658\uc790 \ubaa9\ub85d\uc744 \ubd88\ub7ec\uc62c \uc218 \uc5c6\uc2b5\ub2c8\ub2e4.")
            return

        try:
            docs = list(self.db.collection("patients").list_documents())
            patient_ids = sorted(doc.id for doc in docs)
        except Exception as exc:
            self._set_last_status(TEXT["patient_load_failed"], is_error=True)
            self._log(f"{TEXT['patient_load_failed']}: {exc}")
            return

        previous_patient_id = self.current_patient_id
        previous_manage_patient_id = self._selected_manage_patient_id()
        self.patient_ids = patient_ids
        self.patient_selector.blockSignals(True)
        self.manage_patient_selector.blockSignals(True)
        self.patient_selector.clear()
        self.manage_patient_selector.clear()
        self.patient_selector.addItem(TEXT["patient_placeholder"], "")
        self.manage_patient_selector.addItem(TEXT["patient_placeholder"], "")
        for patient_id in patient_ids:
            self.patient_selector.addItem(patient_id, patient_id)
            self.manage_patient_selector.addItem(patient_id, patient_id)

        if previous_patient_id in patient_ids:
            self.patient_selector.setCurrentIndex(self.patient_selector.findData(previous_patient_id))
        if previous_manage_patient_id in patient_ids:
            self.manage_patient_selector.setCurrentIndex(self.manage_patient_selector.findData(previous_manage_patient_id))

        self.patient_selector.blockSignals(False)
        self.manage_patient_selector.blockSignals(False)

        if not patient_ids:
            self._set_last_status(TEXT["patient_load_empty"], is_error=True)
            self._log(TEXT["patient_load_empty"])
            return

        self._set_last_status(TEXT["patient_load_success"], is_error=False)
        self._log(f"{TEXT['patient_load_success']} ({len(patient_ids)})")

    def create_patient(self):
        patient_id = self.create_patient_id_input.text().strip()
        if not patient_id:
            self._set_last_status(TEXT["patient_id_required"], is_error=True)
            self._log(TEXT["patient_id_required"])
            return

        if self.db is None:
            self._set_last_status(TEXT["firebase_required"], is_error=True)
            self._log("Firestore \ud074\ub77c\uc774\uc5b8\ud2b8\uac00 \uc5c6\uc5b4 \ud658\uc790\ub97c \ucd94\uac00\ud560 \uc218 \uc5c6\uc2b5\ub2c8\ub2e4.")
            return

        data = self._create_environment_form_data()

        try:
            patient_ref = self.db.collection("patients").document(patient_id)
            patient_ref.set(
                {
                    "patientId": patient_id,
                    "createdAt": datetime.now(timezone.utc),
                    "source": "pyqt_monitor",
                },
                merge=True,
            )
            patient_ref.collection("environment").document("main").set(data)
        except Exception as exc:
            self._set_last_status(TEXT["patient_create_failed"], is_error=True)
            self._log(f"{TEXT['patient_create_failed']}: {exc}")
            return

        self.history = []
        self._update_graphs()
        self.current_patient_id = patient_id
        self.load_patient_ids()
        index = self.patient_selector.findData(patient_id)
        if index >= 0:
            self.patient_selector.setCurrentIndex(index)
        self._show_environment_data(data)
        self._set_last_status(TEXT["patient_created"], is_error=False)
        self._log(f"{TEXT['patient_created']} ({patient_id})")
        self._clear_create_form()
        self.show_edit_patient_form()
        self.show_monitor_page()

    def update_patient(self):
        selected_patient_id = self._selected_manage_patient_id()
        patient_id = self.manage_patient_id_input.text().strip()
        if not selected_patient_id:
            self._set_last_status(TEXT["patient_select_required"], is_error=True)
            self._log(TEXT["patient_select_required"])
            return
        if not patient_id:
            self._set_last_status(TEXT["patient_id_required"], is_error=True)
            self._log(TEXT["patient_id_required"])
            return
        if self.db is None:
            self._set_last_status(TEXT["firebase_required"], is_error=True)
            return

        data = self._manage_environment_form_data()
        try:
            if patient_id != selected_patient_id:
                old_ref = self.db.collection("patients").document(selected_patient_id)
                new_ref = self.db.collection("patients").document(patient_id)
                old_parent = old_ref.get()
                new_ref.set((old_parent.to_dict() if old_parent.exists else {}) or {}, merge=True)
                new_ref.set(
                    {
                        "patientId": patient_id,
                        "updatedAt": datetime.now(timezone.utc),
                        "source": "pyqt_monitor",
                    },
                    merge=True,
                )
                new_ref.collection("environment").document("main").set(data)
                self._copy_history(old_ref, new_ref)
                self._delete_patient_documents(selected_patient_id)
            else:
                patient_ref = self.db.collection("patients").document(patient_id)
                patient_ref.set(
                    {
                        "patientId": patient_id,
                        "updatedAt": datetime.now(timezone.utc),
                        "source": "pyqt_monitor",
                    },
                    merge=True,
                )
                patient_ref.collection("environment").document("main").set(data)
        except Exception as exc:
            self._set_last_status(TEXT["patient_update_failed"], is_error=True)
            self._log(f"{TEXT['patient_update_failed']}: {exc}")
            return

        self.current_patient_id = patient_id
        self.load_patient_ids()
        index = self.patient_selector.findData(patient_id)
        if index >= 0:
            self.patient_selector.setCurrentIndex(index)
        manage_index = self.manage_patient_selector.findData(patient_id)
        if manage_index >= 0:
            self.manage_patient_selector.setCurrentIndex(manage_index)
        self._show_environment_data(data)
        self._set_last_status(TEXT["patient_updated"], is_error=False)
        self._log(f"{TEXT['patient_updated']} ({patient_id})")

    def delete_patient(self):
        patient_id = self._selected_manage_patient_id()
        if not patient_id:
            self._set_last_status(TEXT["patient_select_required"], is_error=True)
            self._log(TEXT["patient_select_required"])
            return
        if self.db is None:
            self._set_last_status(TEXT["firebase_required"], is_error=True)
            return

        reply = QMessageBox.question(
            self,
            TEXT["delete_confirm_title"],
            f"{TEXT['delete_confirm_message']}\n\n{patient_id}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self._delete_patient_documents(patient_id)
        except Exception as exc:
            self._set_last_status(TEXT["patient_delete_failed"], is_error=True)
            self._log(f"{TEXT['patient_delete_failed']}: {exc}")
            return

        if patient_id == self.current_patient_id:
            self._stop_realtime_listeners()
            self.current_patient_id = ""
            self.patient_status_label.setText(TEXT["current_patient_none"])
            self._show_empty_values()
            self.history = []
            self._update_graphs()

        self._clear_manage_form()
        self.load_patient_ids()
        self._set_last_status(TEXT["patient_deleted"], is_error=False)
        self._log(f"{TEXT['patient_deleted']} ({patient_id})")

    def _manage_environment_form_data(self):
        return {
            "currentTemp": float(self.manage_current_temp_input.value()),
            "currentHumid": float(self.manage_current_humid_input.value()),
            "targetTemp": float(self.manage_target_temp_input.value()),
            "targetHumid": float(self.manage_target_humid_input.value()),
            "deviceId": self.manage_device_id_input.text().strip() or "manual_device",
            "updatedAt": datetime.now(timezone.utc),
        }

    def _create_environment_form_data(self):
        return {
            "currentTemp": float(self.create_current_temp_input.value()),
            "currentHumid": float(self.create_current_humid_input.value()),
            "targetTemp": float(self.create_target_temp_input.value()),
            "targetHumid": float(self.create_target_humid_input.value()),
            "deviceId": self.create_device_id_input.text().strip() or "manual_device",
            "updatedAt": datetime.now(timezone.utc),
        }

    def _copy_history(self, old_ref, new_ref):
        history_docs = list(old_ref.collection("environment_history").stream())
        if not history_docs:
            return
        batch = self.db.batch()
        for doc in history_docs:
            batch.set(new_ref.collection("environment_history").document(doc.id), doc.to_dict() or {})
        batch.commit()

    def _delete_patient_documents(self, patient_id):
        patient_ref = self.db.collection("patients").document(patient_id)
        batch = self.db.batch()
        batch.delete(patient_ref.collection("environment").document("main"))
        for doc in patient_ref.collection("environment_history").stream():
            batch.delete(doc.reference)
        batch.delete(patient_ref)
        batch.commit()

    def _patient_selection_changed(self):
        patient_id = self._selected_patient_id()
        if patient_id != self.current_patient_id:
            self.history = []
            self._update_graphs()
        if patient_id:
            self.current_patient_id = patient_id
            self.patient_status_label.setText(f"\uc870\ud68c \uc911\uc778 \ud658\uc790 ID: {patient_id}")
            self._start_realtime_listeners(patient_id)
            self.refresh_from_firestore(start_listener=False)

    def _manage_patient_selection_changed(self):
        patient_id = self._selected_manage_patient_id()
        if not patient_id:
            self._clear_manage_form()
            return

        self._load_patient_into_manage_form(patient_id)

    def _clear_manage_form(self):
        self.manage_patient_id_input.clear()
        self.manage_device_id_input.clear()
        self.manage_current_temp_input.setValue(24.0)
        self.manage_current_humid_input.setValue(48.0)
        self.manage_target_temp_input.setValue(25.0)
        self.manage_target_humid_input.setValue(50.0)

    def _clear_create_form(self):
        self.create_patient_id_input.clear()
        self.create_device_id_input.clear()
        self.create_current_temp_input.setValue(24.0)
        self.create_current_humid_input.setValue(48.0)
        self.create_target_temp_input.setValue(25.0)
        self.create_target_humid_input.setValue(50.0)

    def _load_patient_into_manage_form(self, patient_id):
        self.manage_patient_id_input.setText(patient_id)
        if self.db is None:
            return

        try:
            doc = (
                self.db.collection("patients")
                .document(patient_id)
                .collection("environment")
                .document("main")
                .get()
            )
            if not doc.exists:
                return
            data = doc.to_dict() or {}
            self.manage_device_id_input.setText(str(data.get("deviceId") or ""))
            self._set_spinbox_if_number(self.manage_current_temp_input, data.get("currentTemp"))
            self._set_spinbox_if_number(self.manage_current_humid_input, data.get("currentHumid"))
            self._set_spinbox_if_number(self.manage_target_temp_input, data.get("targetTemp"))
            self._set_spinbox_if_number(self.manage_target_humid_input, data.get("targetHumid"))
        except Exception as exc:
            self._log(f"\ud658\uc790 \uc815\ubcf4 \ubd88\ub7ec\uc624\uae30 \uc2e4\ud328: {exc}")

    def _set_spinbox_if_number(self, spinbox, value):
        if is_number(value):
            spinbox.setValue(float(value))

    def _selected_patient_id(self):
        value = self.patient_selector.currentData()
        return str(value).strip() if value else ""

    def _selected_manage_patient_id(self):
        value = self.manage_patient_selector.currentData()
        return str(value).strip() if value else ""

    def _start_realtime_listeners(self, patient_id):
        if self.db is None or not patient_id:
            return

        self._stop_realtime_listeners()

        main_ref = (
            self.db.collection("patients")
            .document(patient_id)
            .collection("environment")
            .document("main")
        )
        history_query = (
            self.db.collection("patients")
            .document(patient_id)
            .collection("environment_history")
            .order_by("sampleIndex")
            .limit(MAX_HISTORY_POINTS)
        )

        def on_main_snapshot(doc_snapshot, changes, read_time):
            try:
                for snapshot in doc_snapshot:
                    if snapshot.exists:
                        self.signals.main_data_changed.emit(snapshot.to_dict() or {})
            except Exception as exc:
                self.signals.listener_error.emit(str(exc))

        def on_history_snapshot(query_snapshot, changes, read_time):
            try:
                history = []
                for snapshot in query_snapshot:
                    data = snapshot.to_dict() or {}
                    history.append(
                        {
                            "time": data.get("updatedAt") or datetime.now(),
                            "currentTemp": data.get("currentTemp"),
                            "currentHumid": data.get("currentHumid"),
                            "targetTemp": data.get("targetTemp"),
                            "targetHumid": data.get("targetHumid"),
                        }
                    )
                self.signals.history_changed.emit(history)
            except Exception as exc:
                self.signals.listener_error.emit(str(exc))

        try:
            self.main_watch = main_ref.on_snapshot(on_main_snapshot)
            self.history_watch = history_query.on_snapshot(on_history_snapshot)
            self._log(TEXT["realtime_started"])
        except Exception as exc:
            self._handle_realtime_error(str(exc))

    def _stop_realtime_listeners(self):
        for watch in (self.main_watch, self.history_watch):
            if watch is not None:
                try:
                    watch.unsubscribe()
                except Exception as exc:
                    self._log(f"\uc2e4\uc2dc\uac04 \uac10\uc2dc \uc911\uc9c0 \uc2e4\ud328: {exc}")
        self.main_watch = None
        self.history_watch = None

    def _handle_realtime_main_data(self, data):
        self._show_environment_data(data, append_history=True)
        message = self._build_warning_message(data)
        self._set_last_status(message, is_error=message != TEXT["normal"])

    def _handle_realtime_history(self, history):
        if not history:
            return
        self.history = history[-MAX_HISTORY_POINTS:]
        self._update_graphs()

    def _handle_realtime_error(self, message):
        self._set_last_status(TEXT["query_failed"], is_error=True)
        self._log(f"\uc2e4\uc2dc\uac04 \ub370\uc774\ud130 \ubc18\uc601 \uc624\ub958: {message}")

    def refresh_from_firestore(self, start_listener=True):
        patient_id = self._selected_patient_id()
        if not patient_id:
            self._set_last_status(TEXT["enter_patient"], is_error=True)
            self._log("\ud658\uc790\uac00 \uc120\ud0dd\ub418\uc9c0 \uc54a\uc544 \uc870\ud68c\ud558\uc9c0 \uc54a\uc558\uc2b5\ub2c8\ub2e4.")
            return

        self.current_patient_id = patient_id
        self.patient_status_label.setText(f"\uc870\ud68c \uc911\uc778 \ud658\uc790 ID: {patient_id}")
        if start_listener:
            self._start_realtime_listeners(patient_id)

        if self.db is None:
            self._set_last_status(TEXT["firebase_required"], is_error=True)
            self._log("Firestore \ud074\ub77c\uc774\uc5b8\ud2b8\uac00 \uc5c6\uc5b4 \uc870\ud68c\ud560 \uc218 \uc5c6\uc2b5\ub2c8\ub2e4.")
            return

        try:
            doc = (
                self.db.collection("patients")
                .document(patient_id)
                .collection("environment")
                .document("main")
                .get()
            )

            if not doc.exists:
                self._show_empty_values()
                self._set_last_status(TEXT["doc_missing"], is_error=True)
                self._log(f"\ubb38\uc11c \uc5c6\uc74c: patients/{patient_id}/environment/main")
                return

            data = doc.to_dict() or {}
            history_loaded = self._load_history_from_firestore(patient_id)
            self._show_environment_data(data, append_history=not history_loaded)
            message = self._build_warning_message(data)
            self._set_last_status(message, is_error=message != TEXT["normal"])
            self._log(f"\uc870\ud68c \uc131\uacf5: patients/{patient_id}/environment/main")
        except Exception as exc:
            self._set_last_status(TEXT["query_failed"], is_error=True)
            self._log(f"{TEXT['query_failed']}: {exc}")

    def show_sample_data(self):
        self.current_patient_id = "sample_patient"
        self.patient_selector.blockSignals(True)
        if self.patient_selector.findData(self.current_patient_id) == -1:
            self.patient_selector.addItem(self.current_patient_id, self.current_patient_id)
        self.patient_selector.setCurrentIndex(self.patient_selector.findData(self.current_patient_id))
        self.patient_selector.blockSignals(False)
        self.patient_status_label.setText(f"\uc870\ud68c \uc911\uc778 \ud658\uc790 ID: {self.current_patient_id}")
        sample_data = {
            "currentTemp": 24.0,
            "currentHumid": 48.0,
            "targetTemp": 25.0,
            "targetHumid": 50.0,
            "deviceId": "sample_device",
            "updatedAt": datetime.now(),
        }
        self._show_environment_data(sample_data)
        self._set_last_status(self._build_warning_message(sample_data), is_error=False)
        self._log(TEXT["sample_displayed"])

    def toggle_auto_refresh(self, checked):
        if checked:
            self.timer.start()
            self._log(TEXT["auto_started"])
            self.refresh_from_firestore()
        else:
            self.timer.stop()
            self._log(TEXT["auto_stopped"])

    def _show_environment_data(self, data, append_history=True):
        current_temp = data.get("currentTemp")
        current_humid = data.get("currentHumid")
        target_temp = data.get("targetTemp")
        target_humid = data.get("targetHumid")

        temp_diff = current_temp - target_temp if is_number(current_temp) and is_number(target_temp) else None
        humid_diff = current_humid - target_humid if is_number(current_humid) and is_number(target_humid) else None

        self.value_labels["currentTemp"].setText(format_number(current_temp, TEMP_UNIT))
        self.value_labels["currentHumid"].setText(format_number(current_humid, HUMID_UNIT))
        self.value_labels["targetTemp"].setText(format_number(target_temp, TEMP_UNIT))
        self.value_labels["targetHumid"].setText(format_number(target_humid, HUMID_UNIT))
        self.value_labels["tempDiff"].setText(format_difference(temp_diff, TEMP_UNIT))
        self.value_labels["humidDiff"].setText(format_difference(humid_diff, HUMID_UNIT))
        self.value_labels["deviceId"].setText(str(data.get("deviceId") or NO_DATA_TEXT))
        self.value_labels["updatedAt"].setText(format_timestamp(data.get("updatedAt")))
        if append_history:
            self._append_history(current_temp, current_humid, target_temp, target_humid)

    def _load_history_from_firestore(self, patient_id):
        try:
            docs = (
                self.db.collection("patients")
                .document(patient_id)
                .collection("environment_history")
                .order_by("sampleIndex")
                .limit(MAX_HISTORY_POINTS)
                .stream()
            )
            history = []
            for doc in docs:
                data = doc.to_dict() or {}
                history.append(
                    {
                        "time": data.get("updatedAt") or datetime.now(),
                        "currentTemp": data.get("currentTemp"),
                        "currentHumid": data.get("currentHumid"),
                        "targetTemp": data.get("targetTemp"),
                        "targetHumid": data.get("targetHumid"),
                    }
                )

            if history:
                self.history = history[-MAX_HISTORY_POINTS:]
                self._update_graphs()
                return True
        except Exception as exc:
            self._log(f"\ud788\uc2a4\ud1a0\ub9ac \uc870\ud68c \uc2e4\ud328: {exc}")
        return False

    def _show_empty_values(self):
        for label in self.value_labels.values():
            label.setText(NO_DATA_TEXT)
        if "tempDiff" in self.value_labels:
            self.value_labels["tempDiff"].setText(UNAVAILABLE_TEXT)
        if "humidDiff" in self.value_labels:
            self.value_labels["humidDiff"].setText(UNAVAILABLE_TEXT)

    def _append_history(self, current_temp, current_humid, target_temp, target_humid):
        has_temp = is_number(current_temp) or is_number(target_temp)
        has_humid = is_number(current_humid) or is_number(target_humid)
        if not has_temp and not has_humid:
            return

        self.history.append(
            {
                "time": datetime.now(),
                "currentTemp": current_temp,
                "currentHumid": current_humid,
                "targetTemp": target_temp,
                "targetHumid": target_humid,
            }
        )
        self.history = self.history[-MAX_HISTORY_POINTS:]
        self._update_graphs()

    def _update_graphs(self):
        temp_points = [
            {
                "time": item.get("time"),
                "current": item.get("currentTemp"),
                "target": item.get("targetTemp"),
            }
            for item in self.history
        ]
        humid_points = [
            {
                "time": item.get("time"),
                "current": item.get("currentHumid"),
                "target": item.get("targetHumid"),
            }
            for item in self.history
        ]
        self.temp_graph.set_points(temp_points)
        self.humid_graph.set_points(humid_points)

    def _build_warning_message(self, data):
        current_temp = data.get("currentTemp")
        target_temp = data.get("targetTemp")
        current_humid = data.get("currentHumid")
        target_humid = data.get("targetHumid")

        temp_warning = (
            is_number(current_temp) and is_number(target_temp) and abs(current_temp - target_temp) >= 2.0
        )
        humid_warning = (
            is_number(current_humid) and is_number(target_humid) and abs(current_humid - target_humid) >= 10.0
        )

        if temp_warning and humid_warning:
            return TEXT["both_warning"]
        if temp_warning:
            return TEXT["temp_warning"]
        if humid_warning:
            return TEXT["humid_warning"]
        return TEXT["normal"]

    def _set_firebase_status(self, message, is_error):
        self.firebase_status_label.setText(message)
        color = "#B4445B" if is_error else "#2F8F6B"
        self.firebase_status_label.setStyleSheet(f"color: {color}; font-weight: 700;")

    def _set_last_status(self, message, is_error):
        self.last_status_label.setText(message)
        color = "#B4445B" if is_error else "#2F8F6B"
        self.last_status_label.setStyleSheet(f"color: {color}; font-weight: 700;")

    def _log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_output.append(f"[{timestamp}] {message}")

    def closeEvent(self, event):
        self._stop_realtime_listeners()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    window = PatientEnvironmentMonitor()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
