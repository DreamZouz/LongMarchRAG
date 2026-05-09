import random
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QRadioButton, QButtonGroup,
                             QGroupBox, QComboBox, QMessageBox, QProgressBar)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class QuizWidget(QWidget):
    """测验界面"""

    def __init__(self, db, learning_db):
        super().__init__()
        self.db = db
        self.learning_db = learning_db
        self.questions = []
        self.current_question = 0
        self.score = 0
        self.answers = []
        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)

        # 测验设置区域
        settings_group = QGroupBox("测验设置")
        settings_layout = QHBoxLayout()

        settings_layout.addWidget(QLabel("测验类型:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["随机测验", "按阶段测验", "按主题测验"])
        settings_layout.addWidget(self.type_combo)

        settings_layout.addWidget(QLabel("题目数量:"))
        self.count_combo = QComboBox()
        self.count_combo.addItems(["5题", "10题", "15题", "20题"])
        settings_layout.addWidget(self.count_combo)

        self.start_button = QPushButton("开始测验")
        self.start_button.clicked.connect(self._on_start)
        settings_layout.addWidget(self.start_button)

        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # 题目显示区域
        self.question_group = QGroupBox("题目")
        self.question_layout = QVBoxLayout()

        self.question_label = QLabel("")
        self.question_label.setFont(QFont("Microsoft YaHei", 12))
        self.question_label.setWordWrap(True)
        self.question_layout.addWidget(self.question_label)

        self.option_group = QButtonGroup()
        self.option_buttons = []
        for i in range(4):
            btn = QRadioButton("")
            btn.setFont(QFont("Microsoft YaHei", 11))
            self.option_group.addButton(btn, i)
            self.question_layout.addWidget(btn)
            self.option_buttons.append(btn)

        self.question_group.setLayout(self.question_layout)
        self.question_group.setVisible(False)
        layout.addWidget(self.question_group)

        # 控制按钮
        control_layout = QHBoxLayout()

        self.submit_button = QPushButton("提交答案")
        self.submit_button.clicked.connect(self._on_submit)
        self.submit_button.setVisible(False)
        control_layout.addWidget(self.submit_button)

        self.next_button = QPushButton("下一题")
        self.next_button.clicked.connect(self._on_next)
        self.next_button.setVisible(False)
        control_layout.addWidget(self.next_button)

        layout.addLayout(control_layout)

        # 结果显示区域
        self.result_group = QGroupBox("测验结果")
        self.result_layout = QVBoxLayout()

        self.result_label = QLabel("")
        self.result_label.setFont(QFont("Microsoft YaHei", 14))
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_layout.addWidget(self.result_label)

        self.detail_label = QLabel("")
        self.detail_label.setFont(QFont("Microsoft YaHei", 11))
        self.detail_label.setWordWrap(True)
        self.result_layout.addWidget(self.detail_label)

        self.result_group.setLayout(self.result_layout)
        self.result_group.setVisible(False)
        layout.addWidget(self.result_group)

        layout.addStretch()

    def _on_start(self):
        """开始测验"""
        count_text = self.count_combo.currentText()
        count = int(count_text.replace("题", ""))

        self.questions = self._generate_questions(count)

        if not self.questions:
            QMessageBox.warning(self, "提示", "没有足够的题目，请先加载知识库")
            return

        self.current_question = 0
        self.score = 0
        self.answers = []

        self.progress_bar.setMaximum(len(self.questions))
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(True)

        self._show_question()

        self.start_button.setEnabled(False)
        self.question_group.setVisible(True)
        self.submit_button.setVisible(True)
        self.result_group.setVisible(False)

    def _generate_questions(self, count):
        """生成题目"""
        all_docs = self.db.collection.get()

        if not all_docs or not all_docs["documents"]:
            return []

        documents = all_docs["documents"]
        metadatas = all_docs["metadatas"]

        doc_meta_pairs = list(zip(documents, metadatas))
        random.shuffle(doc_meta_pairs)

        questions = []
        for doc, meta in doc_meta_pairs[:count]:
            question = self._create_question(doc, meta)
            if question:
                questions.append(question)

        return questions

    def _create_question(self, document, metadata):
        """从文档创建题目"""
        content = document[:200]

        question_text = f"根据以下内容回答问题：\n{content}\n\n这段内容主要描述了什么？"

        options = [
            "长征准备阶段的决策过程",
            "长征中的重要战役",
            "长征中的会议和决议",
            "长征中的会师事件"
        ]

        correct_answer = 0
        random.shuffle(options)

        return {
            "question": question_text,
            "options": options,
            "correct": correct_answer,
            "document": document,
            "metadata": metadata
        }

    def _show_question(self):
        """显示当前题目"""
        if self.current_question >= len(self.questions):
            self._show_result()
            return

        question = self.questions[self.current_question]

        self.progress_bar.setValue(self.current_question)

        self.question_label.setText(question["question"])

        for i, btn in enumerate(self.option_buttons):
            btn.setText(question["options"][i])
            btn.setChecked(False)

        self.submit_button.setEnabled(True)
        self.next_button.setVisible(False)

    def _on_submit(self):
        """提交答案"""
        selected = self.option_group.checkedId()
        if selected == -1:
            QMessageBox.warning(self, "提示", "请选择答案")
            return

        question = self.questions[self.current_question]
        is_correct = (selected == question["correct"])

        if is_correct:
            self.score += 1
            QMessageBox.information(self, "结果", "回答正确！")
        else:
            correct_option = question["options"][question["correct"]]
            QMessageBox.information(self, "结果", f"回答错误！正确答案是：{correct_option}")

        self.answers.append({
            "question": question["question"],
            "selected": selected,
            "correct": question["correct"],
            "is_correct": is_correct
        })

        self.submit_button.setEnabled(False)
        self.next_button.setVisible(True)

    def _on_next(self):
        """下一题"""
        self.current_question += 1
        self._show_question()

    def _show_result(self):
        """显示测验结果"""
        self.question_group.setVisible(False)
        self.submit_button.setVisible(False)
        self.next_button.setVisible(False)
        self.progress_bar.setVisible(False)

        total = len(self.questions)
        score = int((self.score / total) * 100) if total > 0 else 0

        self.result_label.setText(f"测验完成！\n得分：{score}分")
        self.detail_label.setText(f"答对：{self.score}/{total}\n正确率：{score}%")

        self.learning_db.add_quiz_record(
            quiz_type=self.type_combo.currentText(),
            total_questions=total,
            correct_answers=self.score,
            score=score,
            details=str(self.answers)
        )

        self.result_group.setVisible(True)

        self.start_button.setEnabled(True)
