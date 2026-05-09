import random
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QRadioButton, QButtonGroup,
                             QGroupBox, QComboBox, QMessageBox, QProgressBar,
                             QLineEdit, QTextEdit)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from app.core.question_bank import QuestionBank
from app.core.essay_scorer import EssayScorer
from config.settings import ROOT_DIR


class QuizWidget(QWidget):
    """测验界面 - 支持选择题、填空题、判断题、简答题"""

    def __init__(self, db, learning_db):
        super().__init__()
        self.db = db
        self.learning_db = learning_db
        self.question_bank = QuestionBank(str(ROOT_DIR / "data" / "question_bank.json"))
        self.essay_scorer = EssayScorer()

        # Quiz state
        self.objective_questions = []
        self.essay_questions = []
        self.phase = "idle"  # "idle", "objective", "essay", "done"
        self.current_index = 0
        self.objective_score = 0  # correct count
        self.essay_total_score = 0
        self.essay_count = 0
        self.objective_answers = []
        self.essay_answers = []
        self._answered = False

        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)

        # 测验设置区域
        settings_group = QGroupBox("测验设置")
        settings_layout = QHBoxLayout()

        settings_layout.addWidget(QLabel("选择题:"))
        self.choice_count_combo = QComboBox()
        self.choice_count_combo.addItems(["0题", "3题", "5题", "8题", "10题"])
        self.choice_count_combo.setCurrentText("5题")
        settings_layout.addWidget(self.choice_count_combo)

        settings_layout.addWidget(QLabel("判断题:"))
        self.tf_count_combo = QComboBox()
        self.tf_count_combo.addItems(["0题", "3题", "5题", "7题"])
        self.tf_count_combo.setCurrentText("5题")
        settings_layout.addWidget(self.tf_count_combo)

        settings_layout.addWidget(QLabel("简答题:"))
        self.essay_count_combo = QComboBox()
        self.essay_count_combo.addItems(["0题", "1题", "2题", "3题", "5题"])
        self.essay_count_combo.setCurrentText("2题")
        settings_layout.addWidget(self.essay_count_combo)

        self.start_button = QPushButton("开始测验")
        self.start_button.clicked.connect(self._on_start)
        settings_layout.addWidget(self.start_button)

        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # 阶段标签
        self.phase_label = QLabel("")
        self.phase_label.setFont(QFont("Microsoft YaHei", 11))
        self.phase_label.setVisible(False)
        layout.addWidget(self.phase_label)

        # 题目显示区域
        self.question_group = QGroupBox("题目")
        self.question_layout = QVBoxLayout()

        self.question_label = QLabel("")
        self.question_label.setFont(QFont("Microsoft YaHei", 12))
        self.question_label.setWordWrap(True)
        self.question_layout.addWidget(self.question_label)

        # --- Choice radio buttons (for choice / truefalse) ---
        self.choice_widget = QWidget()
        self.choice_layout = QVBoxLayout(self.choice_widget)
        self.choice_layout.setContentsMargins(0, 0, 0, 0)
        self.choice_group = QButtonGroup()
        self.choice_buttons = []
        for i in range(4):
            btn = QRadioButton("")
            btn.setFont(QFont("Microsoft YaHei", 11))
            self.choice_group.addButton(btn, i)
            self.choice_layout.addWidget(btn)
            self.choice_buttons.append(btn)
        self.choice_widget.setVisible(False)
        self.question_layout.addWidget(self.choice_widget)

        # --- Fill input ---
        self.fill_widget = QWidget()
        fill_layout = QVBoxLayout(self.fill_widget)
        fill_layout.setContentsMargins(0, 0, 0, 0)
        fill_layout.addWidget(QLabel("请填写答案："))
        self.fill_input = QLineEdit()
        self.fill_input.setFont(QFont("Microsoft YaHei", 11))
        fill_layout.addWidget(self.fill_input)
        self.fill_widget.setVisible(False)
        self.question_layout.addWidget(self.fill_widget)

        # --- Essay input ---
        self.essay_widget = QWidget()
        essay_layout = QVBoxLayout(self.essay_widget)
        essay_layout.setContentsMargins(0, 0, 0, 0)
        essay_layout.addWidget(QLabel("请作答："))
        self.essay_input = QTextEdit()
        self.essay_input.setFont(QFont("Microsoft YaHei", 11))
        self.essay_input.setMinimumHeight(120)
        essay_layout.addWidget(self.essay_input)
        self.essay_widget.setVisible(False)
        self.question_layout.addWidget(self.essay_widget)

        # --- Feedback label ---
        self.feedback_label = QLabel("")
        self.feedback_label.setFont(QFont("Microsoft YaHei", 11))
        self.feedback_label.setWordWrap(True)
        self.feedback_label.setStyleSheet("color: #333; background-color: #f5f5dc; padding: 8px; border-radius: 4px;")
        self.feedback_label.setVisible(False)
        self.question_layout.addWidget(self.feedback_label)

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

    # ---- Quiz flow ----

    def _on_start(self):
        """开始测验"""
        choice_count = int(self.choice_count_combo.currentText().replace("题", ""))
        tf_count = int(self.tf_count_combo.currentText().replace("题", ""))
        essay_count = int(self.essay_count_combo.currentText().replace("题", ""))

        # 选择题 + 填空题（都属于客观选择类）
        choice_qs = self.question_bank.get_random_by_type("choice", choice_count)
        fill_qs = self.question_bank.get_random_by_type("fill", choice_count)
        self.objective_questions = choice_qs + fill_qs
        random.shuffle(self.objective_questions)

        # 判断题单独抽取
        tf_qs = self.question_bank.get_random_by_type("truefalse", tf_count)
        self.objective_questions += tf_qs

        self.essay_questions = self.question_bank.get_random_by_type("essay", essay_count)

        if not self.objective_questions and not self.essay_questions:
            QMessageBox.warning(self, "提示", "题库为空，请先添加题目")
            return

        # Reset state
        self.phase = "objective" if self.objective_questions else "essay"
        self.current_index = 0
        self.objective_score = 0
        self.essay_total_score = 0
        self.essay_count = 0
        self.objective_answers = []
        self.essay_answers = []
        self._answered = False

        total = len(self.objective_questions) + len(self.essay_questions)
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(True)

        self.start_button.setEnabled(False)
        self.result_group.setVisible(False)
        self.question_group.setVisible(True)

        self._show_current_question()

    def _show_current_question(self):
        """显示当前题目"""
        if self.phase == "objective":
            if self.current_index >= len(self.objective_questions):
                # Transition to essay phase
                if self.essay_questions:
                    self.phase = "essay"
                    self.current_index = 0
                    self._show_current_question()
                    return
                else:
                    self._show_result()
                    return
            self._show_objective_question()
        elif self.phase == "essay":
            if self.current_index >= len(self.essay_questions):
                self._show_result()
                return
            self._show_essay_question()
        else:
            self._show_result()

    def _show_objective_question(self):
        """显示客观题（选择/填空/判断）"""
        q = self.objective_questions[self.current_index]
        qtype = q["type"]
        self._answered = False

        # Phase label
        total_obj = len(self.objective_questions)
        self.phase_label.setText(f"客观题  第 {self.current_index + 1}/{total_obj} 题")
        self.phase_label.setVisible(True)

        # Question text
        type_tag = {"choice": "（选择）", "fill": "（填空）", "truefalse": "（判断）"}.get(qtype, "")
        self.question_label.setText(f"{type_tag} {q['question']}")

        # Hide all input widgets first
        self.choice_widget.setVisible(False)
        self.fill_widget.setVisible(False)
        self.essay_widget.setVisible(False)
        self.feedback_label.setVisible(False)

        # Reset and show appropriate input
        if qtype == "choice":
            self._setup_choice(q)
        elif qtype == "fill":
            self._setup_fill()
        elif qtype == "truefalse":
            self._setup_truefalse()

        self.submit_button.setVisible(True)
        self.submit_button.setEnabled(True)
        self.next_button.setVisible(False)

        self.progress_bar.setValue(self.current_index)

    def _setup_choice(self, q):
        """设置选择题界面"""
        options = q.get("options", [])
        for i, btn in enumerate(self.choice_buttons):
            if i < len(options):
                btn.setText(options[i])
                btn.setVisible(True)
            else:
                btn.setText("")
                btn.setVisible(False)
            btn.setChecked(False)
        self.choice_widget.setVisible(True)

    def _setup_fill(self):
        """设置填空题界面"""
        self.fill_input.clear()
        self.fill_widget.setVisible(True)

    def _setup_truefalse(self):
        """设置判断题界面"""
        for i, btn in enumerate(self.choice_buttons):
            if i == 0:
                btn.setText("正确")
                btn.setVisible(True)
            elif i == 1:
                btn.setText("错误")
                btn.setVisible(True)
            else:
                btn.setText("")
                btn.setVisible(False)
            btn.setChecked(False)
        self.choice_widget.setVisible(True)

    def _show_essay_question(self):
        """显示简答题"""
        q = self.essay_questions[self.current_index]
        self._answered = False

        total_essay = len(self.essay_questions)
        self.phase_label.setText(f"简答题  第 {self.current_index + 1}/{total_essay} 题")
        self.phase_label.setVisible(True)

        self.question_label.setText(f"（简答） {q['question']}")

        # Hide other inputs, show essay
        self.choice_widget.setVisible(False)
        self.fill_widget.setVisible(False)
        self.essay_widget.setVisible(True)
        self.essay_input.clear()
        self.feedback_label.setVisible(False)

        self.submit_button.setVisible(True)
        self.submit_button.setEnabled(True)
        self.next_button.setVisible(False)

        base = len(self.objective_questions)
        self.progress_bar.setValue(base + self.current_index)

    def _on_submit(self):
        """提交答案"""
        if self._answered:
            return

        if self.phase == "objective":
            self._submit_objective()
        elif self.phase == "essay":
            self._submit_essay()

    def _submit_objective(self):
        """提交客观题答案"""
        q = self.objective_questions[self.current_index]
        qtype = q["type"]
        correct_answer = q["answer"]
        explanation = q.get("explanation", "")

        if qtype == "choice":
            selected = self.choice_group.checkedId()
            if selected == -1:
                QMessageBox.warning(self, "提示", "请选择答案")
                return
            is_correct = (selected == correct_answer)
            selected_text = q["options"][selected] if selected < len(q.get("options", [])) else ""
            correct_text = q["options"][correct_answer] if isinstance(correct_answer, int) and correct_answer < len(q.get("options", [])) else str(correct_answer)

        elif qtype == "fill":
            user_text = self.fill_input.text().strip()
            if not user_text:
                QMessageBox.warning(self, "提示", "请填写答案")
                return
            is_correct = (user_text == str(correct_answer))
            selected_text = user_text
            correct_text = str(correct_answer)

        elif qtype == "truefalse":
            selected = self.choice_group.checkedId()
            if selected == -1:
                QMessageBox.warning(self, "提示", "请选择答案")
                return
            user_bool = (selected == 0)  # 0=正确(True), 1=错误(False)
            is_correct = (user_bool == bool(correct_answer))
            selected_text = "正确" if user_bool else "错误"
            correct_text = "正确" if bool(correct_answer) else "错误"
        else:
            return

        if is_correct:
            self.objective_score += 1
            feedback = f"回答正确！"
        else:
            feedback = f"回答错误！正确答案是：{correct_text}"

        if explanation:
            feedback += f"\n\n解析：{explanation}"

        self._answered = True
        self.feedback_label.setText(feedback)
        self.feedback_label.setVisible(True)
        self.feedback_label.setStyleSheet(
            "color: #333; background-color: #d4edda; padding: 8px; border-radius: 4px;" if is_correct
            else "color: #333; background-color: #f8d7da; padding: 8px; border-radius: 4px;"
        )

        self.objective_answers.append({
            "question": q["question"],
            "type": qtype,
            "selected": selected_text,
            "correct": correct_text,
            "is_correct": is_correct
        })

        self.submit_button.setEnabled(False)
        self.next_button.setVisible(True)

    def _submit_essay(self):
        """提交简答题答案"""
        user_text = self.essay_input.toPlainText().strip()
        if not user_text:
            QMessageBox.warning(self, "提示", "请作答后再提交")
            return

        q = self.essay_questions[self.current_index]
        self._answered = True

        # Disable input while scoring
        self.submit_button.setEnabled(False)
        self.essay_input.setReadOnly(True)

        # Score with EssayScorer
        result = self.essay_scorer.score_answer(
            question=q["question"],
            user_answer=user_text,
            reference=q.get("reference_answer", "")
        )

        score = result.get("score", 0)
        feedback = result.get("feedback", "")
        ref_answer = result.get("reference_answer", "")

        self.essay_total_score += score
        self.essay_count += 1

        # Show feedback
        feedback_text = f"得分：{score}/100\n\n{feedback}"
        if ref_answer:
            feedback_text += f"\n\n参考答案：{ref_answer}"

        self.feedback_label.setText(feedback_text)
        self.feedback_label.setVisible(True)

        self.essay_answers.append({
            "question": q["question"],
            "user_answer": user_text,
            "score": score,
            "feedback": feedback,
            "reference": ref_answer
        })

        self.next_button.setVisible(True)

    def _on_next(self):
        """下一题"""
        self.current_index += 1
        self._show_current_question()

    def _show_result(self):
        """显示测验结果"""
        self.phase = "done"
        self.question_group.setVisible(False)
        self.submit_button.setVisible(False)
        self.next_button.setVisible(False)
        self.phase_label.setVisible(False)
        self.progress_bar.setVisible(False)

        # Calculate scores
        total_obj = len(self.objective_questions)
        obj_pct = (self.objective_score / total_obj * 100) if total_obj > 0 else 0

        avg_essay = (self.essay_total_score / self.essay_count) if self.essay_count > 0 else 0

        # Weighted: 60% objective + 40% essay
        final_score = int(obj_pct * 0.6 + avg_essay * 0.4)

        # Build result text
        lines = [f"测验完成！  最终得分：{final_score}分", ""]
        if total_obj > 0:
            lines.append(f"客观题：答对 {self.objective_score}/{total_obj}  得分 {int(obj_pct)}分（权重60%）")
        if self.essay_count > 0:
            lines.append(f"简答题：平均 {int(avg_essay)}分（权重40%）")
        self.result_label.setText("\n".join(lines))

        # Detail
        detail_lines = []
        for i, ans in enumerate(self.objective_answers):
            tag = "V" if ans["is_correct"] else "X"
            detail_lines.append(f"[{tag}] {ans['type']} - {ans['question'][:40]}...")
        for i, ans in enumerate(self.essay_answers):
            detail_lines.append(f"[简答] {ans['question'][:40]}... -> {ans['score']}分")
        self.detail_label.setText("\n".join(detail_lines) if detail_lines else "无详细记录")

        self.result_group.setVisible(True)
        self.start_button.setEnabled(True)

        # Save to database
        total_questions = total_obj + self.essay_count
        details = str(self.objective_answers + self.essay_answers)
        self.learning_db.add_quiz_record(
            quiz_type="综合测验",
            total_questions=total_questions,
            correct_answers=self.objective_score,
            score=final_score,
            details=details
        )
