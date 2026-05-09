from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QGroupBox, QTextEdit, QPushButton, QTabWidget)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class StatsWidget(QWidget):
    """统计界面"""

    def __init__(self, learning_db):
        super().__init__()
        self.learning_db = learning_db
        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)

        tab_widget = QTabWidget()

        # 学习统计标签页
        stats_tab = QWidget()
        stats_layout = QVBoxLayout(stats_tab)

        stats_group = QGroupBox("学习统计")
        stats_group_layout = QVBoxLayout()

        self.total_time_label = QLabel("总学习时间: 0小时0分钟")
        self.total_time_label.setFont(QFont("Microsoft YaHei", 12))
        stats_group_layout.addWidget(self.total_time_label)

        self.qa_count_label = QLabel("问答次数: 0次")
        self.qa_count_label.setFont(QFont("Microsoft YaHei", 12))
        stats_group_layout.addWidget(self.qa_count_label)

        self.quiz_count_label = QLabel("测验次数: 0次")
        self.quiz_count_label.setFont(QFont("Microsoft YaHei", 12))
        stats_group_layout.addWidget(self.quiz_count_label)

        self.avg_score_label = QLabel("平均分数: 0分")
        self.avg_score_label.setFont(QFont("Microsoft YaHei", 12))
        stats_group_layout.addWidget(self.avg_score_label)

        stats_group.setLayout(stats_group_layout)
        stats_layout.addWidget(stats_group)

        refresh_button = QPushButton("刷新统计")
        refresh_button.clicked.connect(self._refresh_stats)
        stats_layout.addWidget(refresh_button)

        stats_layout.addStretch()

        tab_widget.addTab(stats_tab, "学习统计")

        # 问答历史标签页
        qa_tab = QWidget()
        qa_layout = QVBoxLayout(qa_tab)

        self.qa_history_display = QTextEdit()
        self.qa_history_display.setReadOnly(True)
        self.qa_history_display.setFont(QFont("Microsoft YaHei", 10))
        qa_layout.addWidget(self.qa_history_display)

        tab_widget.addTab(qa_tab, "问答历史")

        # 测验历史标签页
        quiz_tab = QWidget()
        quiz_layout = QVBoxLayout(quiz_tab)

        self.quiz_history_display = QTextEdit()
        self.quiz_history_display.setReadOnly(True)
        self.quiz_history_display.setFont(QFont("Microsoft YaHei", 10))
        quiz_layout.addWidget(self.quiz_history_display)

        tab_widget.addTab(quiz_tab, "测验历史")

        layout.addWidget(tab_widget)

        self._refresh_stats()

    def _refresh_stats(self):
        """刷新统计信息"""
        stats = self.learning_db.get_learning_stats()

        total_time = stats.get("total_time", 0)
        hours = total_time // 3600
        minutes = (total_time % 3600) // 60
        self.total_time_label.setText(f"总学习时间: {hours}小时{minutes}分钟")

        qa_count = stats.get("qa_count", 0)
        self.qa_count_label.setText(f"问答次数: {qa_count}次")

        quiz_count = stats.get("quiz_count", 0)
        self.quiz_count_label.setText(f"测验次数: {quiz_count}次")

        total_score = stats.get("total_score", 0)
        avg_score = total_score // quiz_count if quiz_count > 0 else 0
        self.avg_score_label.setText(f"平均分数: {avg_score}分")

        # 加载问答历史
        qa_history = self.learning_db.get_qa_history(limit=20)
        self.qa_history_display.clear()
        self.qa_history_display.append("问答历史记录：\n")
        for record in qa_history:
            question = record["question"]
            timestamp = record["timestamp"]
            self.qa_history_display.append(f"[{timestamp}] 问: {question}")
            self.qa_history_display.append("")

        # 加载测验历史
        quiz_history = self.learning_db.get_quiz_history(limit=20)
        self.quiz_history_display.clear()
        self.quiz_history_display.append("测验历史记录：\n")
        for record in quiz_history:
            quiz_type = record["quiz_type"]
            score = record["score"]
            timestamp = record["timestamp"]
            self.quiz_history_display.append(f"[{timestamp}] {quiz_type}: {score}分")
            self.quiz_history_display.append("")
