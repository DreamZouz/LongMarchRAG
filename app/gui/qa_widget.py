from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLineEdit, QPushButton, QLabel, QComboBox,
                             QGroupBox, QTextBrowser)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from app.utils.markdown_renderer import render_markdown_to_browser


class QAWidget(QWidget):
    """问答界面"""

    def __init__(self, retriever, generator, learning_db):
        super().__init__()
        self.retriever = retriever
        self.generator = generator
        self.learning_db = learning_db
        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        # 问题输入区域
        input_group = QGroupBox("提问")
        input_layout = QVBoxLayout()

        self.question_input = QLineEdit()
        self.question_input.setPlaceholderText("请输入您的问题，例如：遵义会议的意义是什么？")
        self.question_input.returnPressed.connect(self._on_ask)
        self.question_input.setMinimumHeight(36)
        input_layout.addWidget(self.question_input)

        button_layout = QHBoxLayout()

        self.ask_button = QPushButton("提问")
        self.ask_button.clicked.connect(self._on_ask)
        self.ask_button.setMinimumHeight(34)
        button_layout.addWidget(self.ask_button)

        self.clear_button = QPushButton("清空")
        self.clear_button.clicked.connect(self._on_clear)
        self.clear_button.setMinimumHeight(34)
        self.clear_button.setStyleSheet("""
            QPushButton {
                background-color: #F1F5F9;
                color: #475569;
                border: 1px solid #E2E8F0;
            }
            QPushButton:hover {
                background-color: #E2E8F0;
            }
        """)
        button_layout.addWidget(self.clear_button)

        button_layout.addWidget(QLabel("回答模式:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["自动", "纯检索", "LLM模式"])
        button_layout.addWidget(self.mode_combo)
        button_layout.addStretch()

        input_layout.addLayout(button_layout)
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # 回答显示区域 - 使用QTextBrowser支持Markdown渲染
        answer_group = QGroupBox("回答")
        answer_layout = QVBoxLayout()

        self.answer_display = QTextBrowser()
        self.answer_display.setOpenExternalLinks(False)
        self.answer_display.setFont(QFont("Microsoft YaHei", 18))
        self.answer_display.setPlaceholderText("输入问题后，答案将在此处显示...")
        answer_layout.addWidget(self.answer_display)

        answer_group.setLayout(answer_layout)
        layout.addWidget(answer_group, stretch=1)

        # 历史记录区域
        history_group = QGroupBox("问答历史")
        history_layout = QVBoxLayout()

        self.history_display = QTextBrowser()
        self.history_display.setFont(QFont("Microsoft YaHei", 18))
        self.history_display.setMaximumHeight(180)
        self.history_display.setPlaceholderText("暂无历史记录")
        history_layout.addWidget(self.history_display)

        history_group.setLayout(history_layout)
        layout.addWidget(history_group)

        self._load_history()

    def _on_ask(self):
        """处理提问"""
        question = self.question_input.text().strip()
        if not question:
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.warning(self, "提示", "请输入问题")
            return

        mode_text = self.mode_combo.currentText()
        mode_map = {"自动": "auto", "纯检索": "retrieval", "LLM模式": "llm"}
        mode = mode_map.get(mode_text, "auto")

        search_results = self.retriever.retrieve(question)
        answer = self.generator.generate_answer(question, search_results, mode=mode)

        render_markdown_to_browser(self.answer_display, answer)

        sources = "\n".join([r.get("metadata", {}).get("source", "") for r in search_results[:3]])
        self.learning_db.add_qa_record(question, answer, sources, mode)

        self._load_history()
        self.question_input.clear()

    def _on_clear(self):
        """清空"""
        self.question_input.clear()
        self.answer_display.clear()

    def _load_history(self):
        """加载历史记录"""
        history = self.learning_db.get_qa_history(limit=10)
        if not history:
            self.history_display.setHtml("<p style='color:#94A3B8;'>暂无历史记录</p>")
            return

        lines = []
        for record in history:
            question = record["question"]
            timestamp = record["timestamp"]
            lines.append(f"<div style='padding:8px 0;border-bottom:1px solid #F1F5F9;'>"
                         f"<span style='color:#94A3B8;font-size:20px;'>{timestamp}</span><br/>"
                         f"<span style='color:#1E293B;font-size:22px;'>{question}</span></div>")
        self.history_display.setHtml("".join(lines))
