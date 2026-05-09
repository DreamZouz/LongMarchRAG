from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QGroupBox, QPushButton, QTabWidget, QTextBrowser)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


from app.gui.theme import COLORS


class StatsWidget(QWidget):
    """统计界面"""

    def __init__(self, learning_db):
        super().__init__()
        self.learning_db = learning_db
        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        tab_widget = QTabWidget()
        tab_widget.setDocumentMode(True)

        # 学习统计标签页
        stats_tab = QWidget()
        stats_layout = QVBoxLayout(stats_tab)
        stats_layout.setSpacing(12)

        # 统计卡片容器
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(12)

        self.stat_cards = {}
        card_configs = [
            ("total_time", "总学习时间", "0小时0分钟", COLORS["primary"]),
            ("qa_count", "问答次数", "0次", COLORS["success"]),
            ("quiz_count", "测验次数", "0次", COLORS["accent"]),
            ("avg_score", "平均分数", "0分", COLORS["primary_dark"]),
        ]

        for key, title, default_val, color in card_configs:
            card = QGroupBox()
            card.setFixedHeight(100)
            card.setStyleSheet(f"""
                QGroupBox {{
                    border: 1px solid {COLORS['border']};
                    border-top: 3px solid {color};
                    border-radius: 8px;
                    background: {COLORS['bg_card']};
                    padding: 12px;
                    margin-top: 0;
                }}
            """)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(12, 8, 12, 8)

            title_label = QLabel(title)
            title_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 20px; border:none;")
            card_layout.addWidget(title_label)

            val_label = QLabel(default_val)
            val_label.setStyleSheet(f"color: {color}; font-size: 36px; font-weight: bold; border:none;")
            card_layout.addWidget(val_label)

            self.stat_cards[key] = val_label
            cards_layout.addWidget(card)

        stats_layout.addLayout(cards_layout)

        refresh_button = QPushButton("刷新统计")
        refresh_button.setFixedWidth(120)
        refresh_button.clicked.connect(self._refresh_stats)
        stats_layout.addWidget(refresh_button, alignment=Qt.AlignLeft)

        stats_layout.addStretch()

        tab_widget.addTab(stats_tab, "学习统计")

        # 问答历史标签页
        qa_tab = QWidget()
        qa_layout = QVBoxLayout(qa_tab)

        self.qa_history_display = QTextBrowser()
        self.qa_history_display.setFont(QFont("Microsoft YaHei", 18))
        self.qa_history_display.setPlaceholderText("暂无问答历史")
        qa_layout.addWidget(self.qa_history_display)

        tab_widget.addTab(qa_tab, "问答历史")

        # 测验历史标签页
        quiz_tab = QWidget()
        quiz_layout = QVBoxLayout(quiz_tab)

        self.quiz_history_display = QTextBrowser()
        self.quiz_history_display.setFont(QFont("Microsoft YaHei", 18))
        self.quiz_history_display.setPlaceholderText("暂无测验历史")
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
        self.stat_cards["total_time"].setText(f"{hours}小时{minutes}分钟")

        qa_count = stats.get("qa_count", 0)
        self.stat_cards["qa_count"].setText(f"{qa_count}次")

        quiz_count = stats.get("quiz_count", 0)
        self.stat_cards["quiz_count"].setText(f"{quiz_count}次")

        total_score = stats.get("total_score", 0)
        avg_score = total_score // quiz_count if quiz_count > 0 else 0
        self.stat_cards["avg_score"].setText(f"{avg_score}分")

        # 问答历史
        qa_history = self.learning_db.get_qa_history(limit=20)
        if qa_history:
            lines = []
            for record in qa_history:
                q = record["question"]
                ts = record["timestamp"]
                lines.append(
                    f"<div style='padding:8px 0;border-bottom:1px solid {COLORS['divider']};'>"
                    f"<span style='color:{COLORS['text_secondary']};font-size:20px;'>{ts}</span><br/>"
                    f"<span style='color:{COLORS['text']};font-size:22px;'>{q}</span></div>"
                )
            self.qa_history_display.setHtml("".join(lines))
        else:
            self.qa_history_display.setHtml(f"<p style='color:{COLORS['text_secondary']};'>暂无问答历史</p>")

        # 测验历史
        quiz_history = self.learning_db.get_quiz_history(limit=20)
        if quiz_history:
            lines = []
            for record in quiz_history:
                qt = record["quiz_type"]
                score = record["score"]
                ts = record["timestamp"]
                score_color = COLORS["success"] if score >= 60 else COLORS["danger"]
                lines.append(
                    f"<div style='padding:8px 0;border-bottom:1px solid {COLORS['divider']};'>"
                    f"<span style='color:{COLORS['text_secondary']};font-size:20px;'>{ts}</span><br/>"
                    f"<span style='color:{COLORS['text']};font-size:22px;'>{qt}</span> — "
                    f"<span style='color:{score_color};font-weight:bold;font-size:24px;'>{score}分</span></div>"
                )
            self.quiz_history_display.setHtml("".join(lines))
        else:
            self.quiz_history_display.setHtml(f"<p style='color:{COLORS['text_secondary']};'>暂无测验历史</p>")
