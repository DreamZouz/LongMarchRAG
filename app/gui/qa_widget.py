from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
                             QLineEdit, QPushButton, QLabel, QComboBox,
                             QGroupBox, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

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

        # 问题输入区域
        input_group = QGroupBox("提问")
        input_layout = QVBoxLayout()

        self.question_input = QLineEdit()
        self.question_input.setPlaceholderText("请输入您的问题，例如：遵义会议的意义是什么？")
        self.question_input.returnPressed.connect(self._on_ask)
        input_layout.addWidget(self.question_input)

        button_layout = QHBoxLayout()

        self.ask_button = QPushButton("提问")
        self.ask_button.clicked.connect(self._on_ask)
        button_layout.addWidget(self.ask_button)

        self.clear_button = QPushButton("清空")
        self.clear_button.clicked.connect(self._on_clear)
        button_layout.addWidget(self.clear_button)

        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["自动", "纯检索", "LLM模式"])
        button_layout.addWidget(QLabel("回答模式:"))
        button_layout.addWidget(self.mode_combo)

        input_layout.addLayout(button_layout)
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # 回答显示区域
        answer_group = QGroupBox("回答")
        answer_layout = QVBoxLayout()

        self.answer_display = QTextEdit()
        self.answer_display.setReadOnly(True)
        self.answer_display.setFont(QFont("Microsoft YaHei", 11))
        answer_layout.addWidget(self.answer_display)

        answer_group.setLayout(answer_layout)
        layout.addWidget(answer_group)

        # 历史记录区域
        history_group = QGroupBox("问答历史")
        history_layout = QVBoxLayout()

        self.history_display = QTextEdit()
        self.history_display.setReadOnly(True)
        self.history_display.setMaximumHeight(200)
        history_layout.addWidget(self.history_display)

        history_group.setLayout(history_layout)
        layout.addWidget(history_group)

        self._load_history()

    def _on_ask(self):
        """处理提问"""
        question = self.question_input.text().strip()
        if not question:
            QMessageBox.warning(self, "提示", "请输入问题")
            return

        mode_text = self.mode_combo.currentText()
        mode_map = {"自动": "auto", "纯检索": "retrieval", "LLM模式": "llm"}
        mode = mode_map.get(mode_text, "auto")

        search_results = self.retriever.retrieve(question)
        answer = self.generator.generate_answer(question, search_results, mode=mode)

        self.answer_display.setText(answer)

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
        self.history_display.clear()

        for record in history:
            question = record["question"]
            timestamp = record["timestamp"]
            self.history_display.append(f"[{timestamp}] {question}")
