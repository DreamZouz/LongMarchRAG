from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLineEdit, QPushButton, QLabel, QComboBox,
                             QGroupBox, QListWidget, QListWidgetItem, QSplitter,
                             QTextBrowser)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from app.utils.markdown_renderer import md_to_html


class SearchWidget(QWidget):
    """检索界面"""

    def __init__(self, retriever):
        super().__init__()
        self.retriever = retriever
        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        # 搜索区域
        search_group = QGroupBox("搜索")
        search_layout = QVBoxLayout()

        input_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入关键词搜索...")
        self.search_input.returnPressed.connect(self._on_search)
        self.search_input.setMinimumHeight(36)
        input_layout.addWidget(self.search_input)

        self.search_button = QPushButton("搜索")
        self.search_button.clicked.connect(self._on_search)
        self.search_button.setMinimumHeight(36)
        input_layout.addWidget(self.search_button)

        search_layout.addLayout(input_layout)

        # 筛选条件
        filter_layout = QHBoxLayout()

        filter_layout.addWidget(QLabel("阶段:"))
        self.stage_combo = QComboBox()
        self.stage_combo.addItems([
            "全部阶段",
            "长征准备阶段",
            "长征失利阶段",
            "长征转折阶段",
            "坚持北上和南下分裂阶段",
            "发展巩固和南下受挫阶段",
            "大会师阶段"
        ])
        filter_layout.addWidget(self.stage_combo)

        filter_layout.addWidget(QLabel("主题:"))
        self.topic_combo = QComboBox()
        self.topic_combo.addItems([
            "全部主题",
            "会议",
            "战役",
            "战斗",
            "会师",
            "决策",
            "行军"
        ])
        filter_layout.addWidget(self.topic_combo)
        filter_layout.addStretch()

        search_layout.addLayout(filter_layout)
        search_group.setLayout(search_layout)
        layout.addWidget(search_group)

        # 结果显示区域
        splitter = QSplitter(Qt.Horizontal)

        self.result_list = QListWidget()
        self.result_list.setFont(QFont("Microsoft YaHei", 18))
        self.result_list.setMinimumWidth(250)
        self.result_list.currentItemChanged.connect(self._on_item_selected)
        splitter.addWidget(self.result_list)

        self.detail_display = QTextBrowser()
        self.detail_display.setOpenExternalLinks(False)
        self.detail_display.setFont(QFont("Microsoft YaHei", 18))
        self.detail_display.setPlaceholderText("选择左侧条目查看详情")
        splitter.addWidget(self.detail_display)

        splitter.setSizes([300, 500])
        layout.addWidget(splitter, stretch=1)

        # 状态栏
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #64748B; font-size: 14px;")
        layout.addWidget(self.status_label)

    def _on_search(self):
        """执行搜索"""
        query = self.search_input.text().strip()
        if not query:
            return

        stage = self.stage_combo.currentText()
        topic = self.topic_combo.currentText()

        stage_filter = None if stage == "全部阶段" else stage
        topic_filter = None if topic == "全部主题" else topic

        results = self.retriever.retrieve(
            query,
            stage=stage_filter,
            topic=topic_filter
        )

        self._show_results(results)

    def _show_results(self, results):
        """显示搜索结果"""
        self.result_list.clear()
        self.detail_display.clear()

        if not results:
            self.status_label.setText("未找到相关结果")
            return

        self.status_label.setText(f"找到 {len(results)} 条结果")

        for result in results:
            content = result["content"]
            metadata = result.get("metadata", {})
            stage = metadata.get("stage", "")
            topic = metadata.get("topic", "")

            item_text = f"[{stage}] {topic}: {content[:50]}..."
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, result)
            self.result_list.addItem(item)

    def _on_item_selected(self, current, previous):
        """处理项目选择"""
        if current is None:
            return

        result = current.data(Qt.UserRole)
        if result:
            content = result["content"]
            metadata = result.get("metadata", {})

            people_raw = metadata.get("people", "")
            if isinstance(people_raw, list):
                people_str = ", ".join(people_raw)
            else:
                people_str = str(people_raw) if people_raw else "未知"

            stage = metadata.get("stage", "未知")
            topic = metadata.get("topic", "未知")
            time_range = metadata.get("time_range", "未知")
            location = metadata.get("location", "未知")
            source = metadata.get("source", "未知")

            # 构建HTML详情
            html = f"""
            <div style="font-family:'Microsoft YaHei','微软雅黑';font-size:22px;line-height:2;color:#1E293B;">
                <div style="background:#F8FAFC;border-radius:8px;padding:14px 18px;margin-bottom:14px;">
                    <div style="display:inline-block;background:#2563EB;color:#fff;padding:5px 16px;
                                border-radius:4px;font-size:20px;margin-right:8px;">{stage}</div>
                    <div style="display:inline-block;background:#DBEAFE;color:#1E40AF;padding:5px 16px;
                                border-radius:4px;font-size:20px;">{topic}</div>
                </div>
                <div style="margin-bottom:14px;padding:18px;background:#FFFFFF;border:1px solid #E2E8F0;
                            border-radius:8px;">
                    {md_to_html(content)}
                </div>
                <table style="width:100%;border-collapse:collapse;font-size:20px;">
                    <tr><td style="padding:12px 18px;background:#F1F5F9;color:#64748B;width:60px;
                                   border:1px solid #E2E8F0;font-family:'KaiTi','楷体',serif;font-weight:600;">人物</td>
                        <td style="padding:12px 18px;border:1px solid #E2E8F0;">{people_str}</td></tr>
                    <tr><td style="padding:12px 18px;background:#F1F5F9;color:#64748B;border:1px solid #E2E8F0;
                                   font-family:'KaiTi','楷体',serif;font-weight:600;">时间</td>
                        <td style="padding:12px 18px;border:1px solid #E2E8F0;">{time_range}</td></tr>
                    <tr><td style="padding:12px 18px;background:#F1F5F9;color:#64748B;border:1px solid #E2E8F0;
                                   font-family:'KaiTi','楷体',serif;font-weight:600;">地点</td>
                        <td style="padding:12px 18px;border:1px solid #E2E8F0;">{location}</td></tr>
                    <tr><td style="padding:12px 18px;background:#F1F5F9;color:#64748B;border:1px solid #E2E8F0;
                                   font-family:'KaiTi','楷体',serif;font-weight:600;">来源</td>
                        <td style="padding:12px 18px;border:1px solid #E2E8F0;">{source}</td></tr>
                </table>
            </div>
            """
            self.detail_display.setHtml(html)
