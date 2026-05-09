from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QTabWidget, QLabel, QStatusBar, QMessageBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from config.settings import APP_NAME, APP_VERSION, WINDOW_WIDTH, WINDOW_HEIGHT

class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self, qa_widget, quiz_widget, search_widget, stats_widget):
        super().__init__()
        self.qa_widget = qa_widget
        self.quiz_widget = quiz_widget
        self.search_widget = search_widget
        self.stats_widget = stats_widget
        self.learning_time = 0
        self._init_ui()
        self._start_timer()

    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)

        title_label = QLabel(APP_NAME)
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)

        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(self.qa_widget, "智能问答")
        self.tab_widget.addTab(self.quiz_widget, "知识测验")
        self.tab_widget.addTab(self.search_widget, "知识检索")
        self.tab_widget.addTab(self.stats_widget, "学习统计")
        layout.addWidget(self.tab_widget)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")

        self.time_label = QLabel("学习时间: 00:00:00")
        self.status_bar.addPermanentWidget(self.time_label)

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
