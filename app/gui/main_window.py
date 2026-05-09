from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QTabWidget, QLabel, QStatusBar, QMessageBox,
                             QApplication, QFrame)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QIcon
from pathlib import Path

from app.gui.theme import COLORS, create_icon, get_tab_icons, get_title_font, get_heading_font, build_stylesheet


# 基准宽度：1200px时字号为设计基准值
_BASE_WIDTH = 1200


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self, qa_widget, quiz_widget, search_widget, stats_widget):
        super().__init__()
        self.qa_widget = qa_widget
        self.quiz_widget = quiz_widget
        self.search_widget = search_widget
        self.stats_widget = stats_widget
        self.learning_time = 0
        self._scale = 1.0
        self._init_ui()
        self._start_timer()

    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("长征知识问答系统")
        self.setWindowIcon(QIcon(str(Path(__file__).parent / "logo.png")))
        self.setMinimumSize(900, 600)
        self.showMaximized()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self._main_layout = QVBoxLayout(central_widget)
        self._main_layout.setContentsMargins(20, 16, 20, 10)
        self._main_layout.setSpacing(10)

        # 顶部标题区域
        self._header = QFrame()
        self._header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {COLORS["primary"]}, stop:1 {COLORS["primary_dark"]});
                border-radius: 12px;
            }}
        """)
        self._header_layout = QVBoxLayout(self._header)
        self._header_layout.setContentsMargins(32, 20, 32, 20)

        self._title_label = QLabel("长征知识问答系统")
        self._title_label.setAlignment(Qt.AlignCenter)
        self._title_label.setStyleSheet("color: #FFFFFF; background: transparent; border: none;")
        self._header_layout.addWidget(self._title_label)

        self._subtitle_label = QLabel("基于 RAG 的红军长征历史智能学习平台")
        self._subtitle_label.setAlignment(Qt.AlignCenter)
        self._subtitle_label.setStyleSheet("color: rgba(255,255,255,0.85); background: transparent; border: none;")
        self._header_layout.addWidget(self._subtitle_label)

        self._main_layout.addWidget(self._header)

        # 标签页
        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)

        tab_configs = [
            ("智能问答", self.qa_widget),
            ("知识测验", self.quiz_widget),
            ("知识检索", self.search_widget),
            ("学习统计", self.stats_widget),
        ]
        self._icon_funcs = get_tab_icons()
        for i, (name, widget) in enumerate(tab_configs):
            icon = create_icon(self._icon_funcs[i], 32)
            self.tab_widget.addTab(widget, icon, name)

        self._main_layout.addWidget(self.tab_widget)

        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")

        self.time_label = QLabel("学习时间: 00:00:00")
        self.time_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 14px; padding: 0 8px;")
        self.status_bar.addPermanentWidget(self.time_label)

        # 首次应用缩放（用屏幕宽度作为初始基准）
        screen = QApplication.primaryScreen().availableGeometry()
        self._apply_scale(screen.width())

    def resizeEvent(self, event):
        """窗口大小变化时缩放字体"""
        if hasattr(self, '_title_label'):
            self._apply_scale(event.size().width())
        super().resizeEvent(event)

    def _apply_scale(self, width):
        """根据窗口宽度计算缩放比例并应用"""
        scale = max(0.8, width / _BASE_WIDTH)
        if abs(scale - self._scale) < 0.02:
            return
        self._scale = scale

        # 标题字体
        title_size = max(28, int(40 * scale))
        self._title_label.setFont(get_title_font(title_size))

        subtitle_size = max(14, int(18 * scale))
        self._subtitle_label.setFont(get_heading_font(subtitle_size))

        # 标签页图标
        icon_size = max(24, int(32 * scale))
        for i in range(self.tab_widget.count()):
            icon = create_icon(self._icon_funcs[i], icon_size)
            self.tab_widget.setTabIcon(i, icon)

        # 全局样式表（动态缩放字号）
        app = QApplication.instance()
        if app:
            app.setStyleSheet(build_stylesheet(scale))

        # 状态栏
        status_size = max(12, int(14 * scale))
        self.time_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: {status_size}px; padding: 0 8px;"
        )

        # 全局应用字体
        body_size = max(13, int(15 * scale))
        app_font = QFont("Microsoft YaHei", body_size)
        if app:
            app.setFont(app_font)

    def _start_timer(self):
        """启动学习时间计时器"""
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_time)
        self.timer.start(1000)

    def _update_time(self):
        """更新学习时间"""
        self.learning_time += 1
        hours = self.learning_time // 3600
        minutes = (self.learning_time % 3600) // 60
        seconds = self.learning_time % 60
        self.time_label.setText(f"学习时间: {hours:02d}:{minutes:02d}:{seconds:02d}")

    def get_learning_time(self):
        """获取学习时间（秒）"""
        return self.learning_time

    def closeEvent(self, event):
        """关闭事件"""
        reply = QMessageBox.question(self, '退出', '确定要退出吗？',
                                   QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()
