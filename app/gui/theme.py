"""应用主题和样式"""
from PyQt5.QtGui import QColor, QPainter, QPixmap, QFont, QIcon
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtWidgets import QApplication, QWidget


# 颜色方案 - 清新简洁
COLORS = {
    "primary": "#2563EB",       # 主色调 - 蓝色
    "primary_light": "#DBEAFE", # 浅蓝
    "primary_dark": "#1E40AF",  # 深蓝
    "accent": "#F59E0B",        # 强调色 - 琥珀
    "success": "#10B981",       # 成功 - 绿色
    "danger": "#EF4444",        # 错误 - 红色
    "bg": "#F8FAFC",            # 页面背景
    "bg_card": "#FFFFFF",       # 卡片背景
    "bg_input": "#F1F5F9",      # 输入框背景
    "text": "#1E293B",          # 主文字
    "text_secondary": "#64748B",# 次要文字
    "border": "#E2E8F0",        # 边框
    "divider": "#F1F5F9",       # 分割线
}

# 字体方案
FONTS = {
    "title": '"STXingkai", "华文行楷", "KaiTi", "楷体", "Microsoft YaHei", serif',
    "heading": '"KaiTi", "楷体", "STXinwei", "华文新魏", "Microsoft YaHei", serif',
    "body": '"Microsoft YaHei", "微软雅黑", "PingFang SC", sans-serif',
    "mono": '"Consolas", "Courier New", monospace',
}


def _px(base, scale):
    """按比例缩放像素值，最小不低于base的70%"""
    return max(int(base * 0.7), int(base * scale))


def build_stylesheet(scale=1.0):
    """根据缩放比例生成全局样式表"""
    s = lambda b: _px(b, scale)  # noqa: E731
    return f"""
QMainWindow {{
    background-color: #F8FAFC;
}}

QWidget {{
    font-family: {FONTS["body"]};
    font-size: {s(15)}px;
    color: #1E293B;
}}

QTabWidget::pane {{
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    background-color: #FFFFFF;
    top: -1px;
}}

QTabBar::tab {{
    padding: {s(10)}px {s(24)}px;
    margin-right: 4px;
    border: 1px solid transparent;
    border-bottom: none;
    border-radius: 8px 8px 0 0;
    color: #64748B;
    font-size: {s(16)}px;
    font-weight: 500;
    background: transparent;
}}

QTabBar::tab:selected {{
    background-color: #FFFFFF;
    color: #2563EB;
    border-color: #E2E8F0;
    font-weight: 600;
}}

QTabBar::tab:hover:!selected {{
    background-color: #F1F5F9;
    color: #1E293B;
}}

QGroupBox {{
    font-size: {s(16)}px;
    font-weight: 600;
    color: #1E293B;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    margin-top: 12px;
    padding: {s(16)}px {s(12)}px {s(12)}px {s(12)}px;
    background-color: #FFFFFF;
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 14px;
    background-color: #FFFFFF;
    color: #2563EB;
    font-family: {FONTS["heading"]};
}}

QPushButton {{
    background-color: #2563EB;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: {s(10)}px {s(24)}px;
    font-size: {s(15)}px;
    font-weight: 500;
    min-height: {s(24)}px;
}}

QPushButton:hover {{
    background-color: #1E40AF;
}}

QPushButton:pressed {{
    background-color: #1E3A8A;
}}

QPushButton:disabled {{
    background-color: #CBD5E1;
    color: #94A3B8;
}}

QLineEdit {{
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: {s(10)}px {s(14)}px;
    font-size: {s(15)}px;
    background-color: #F8FAFC;
    color: #1E293B;
}}

QLineEdit:focus {{
    border-color: #2563EB;
    background-color: #FFFFFF;
}}

QTextEdit {{
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: {s(10)}px;
    font-size: {s(15)}px;
    background-color: #FFFFFF;
    color: #1E293B;
}}

QTextBrowser {{
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: {s(10)}px;
    font-size: {s(15)}px;
    background-color: #FFFFFF;
    color: #1E293B;
}}

QComboBox {{
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: {s(8)}px {s(14)}px;
    font-size: {s(15)}px;
    background-color: #FFFFFF;
    color: #1E293B;
    min-width: {s(90)}px;
}}

QComboBox:focus {{
    border-color: #2563EB;
}}

QComboBox::drop-down {{
    border: none;
    width: {s(28)}px;
}}

QComboBox::down-arrow {{
    image: none;
    border-left: 6px solid transparent;
    border-right: 6px solid transparent;
    border-top: 7px solid #64748B;
    margin-right: 8px;
}}

QComboBox QAbstractItemView {{
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    background-color: #FFFFFF;
    selection-background-color: #DBEAFE;
    selection-color: #1E293B;
    padding: 6px;
    font-size: {s(15)}px;
}}

QRadioButton {{
    spacing: {s(10)}px;
    font-size: {s(15)}px;
    color: #1E293B;
    padding: 6px;
}}

QRadioButton::indicator {{
    width: {s(20)}px;
    height: {s(20)}px;
    border-radius: {s(10)}px;
    border: 2px solid #CBD5E1;
    background-color: #FFFFFF;
}}

QRadioButton::indicator:checked {{
    border-color: #2563EB;
    background-color: #2563EB;
}}

QRadioButton::indicator:hover {{
    border-color: #2563EB;
}}

QProgressBar {{
    border: none;
    border-radius: 5px;
    background-color: #E2E8F0;
    text-align: center;
    font-size: {s(13)}px;
    color: #FFFFFF;
    min-height: {s(10)}px;
    max-height: {s(10)}px;
}}

QProgressBar::chunk {{
    background-color: #2563EB;
    border-radius: 5px;
}}

QListWidget {{
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    background-color: #FFFFFF;
    font-size: {s(15)}px;
    outline: none;
}}

QListWidget::item {{
    padding: {s(10)}px {s(14)}px;
    border-bottom: 1px solid #F1F5F9;
}}

QListWidget::item:selected {{
    background-color: #DBEAFE;
    color: #1E293B;
}}

QListWidget::item:hover {{
    background-color: #F1F5F9;
}}

QSplitter::handle {{
    background-color: #E2E8F0;
    width: 2px;
}}

QStatusBar {{
    background-color: #F8FAFC;
    border-top: 1px solid #E2E8F0;
    color: #64748B;
    font-size: {s(14)}px;
}}

QScrollBar:vertical {{
    border: none;
    background-color: #F8FAFC;
    width: 10px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background-color: #CBD5E1;
    border-radius: 5px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: #94A3B8;
}}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {{
    height: 0;
    background: none;
}}

QMessageBox {{
    font-size: {s(15)}px;
}}

QMessageBox QLabel {{
    font-size: {s(15)}px;
}}
"""


# 默认样式表（scale=1.0）
GLOBAL_STYLESHEET = build_stylesheet(1.0)


def create_icon(draw_func, size=48):
    """根据绘制函数创建图标"""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    draw_func(painter, size)
    painter.end()
    return QIcon(pixmap)


def draw_qa_icon(painter, size):
    """问答图标 - 对话气泡+问号"""
    s = size
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(COLORS["primary"]))
    painter.drawRoundedRect(int(s*0.1), int(s*0.08), int(s*0.8), int(s*0.6), int(s*0.15), int(s*0.15))
    from PyQt5.QtGui import QPainterPath
    path = QPainterPath()
    path.moveTo(int(s*0.25), int(s*0.68))
    path.lineTo(int(s*0.35), int(s*0.85))
    path.lineTo(int(s*0.45), int(s*0.68))
    painter.drawPath(path)
    painter.setPen(QColor("#FFFFFF"))
    font = QFont("Microsoft YaHei", int(s * 0.35), QFont.Bold)
    painter.setFont(font)
    painter.drawText(pixmap_rect(size), Qt.AlignCenter, "?")


def draw_quiz_icon(painter, size):
    """测验图标 - 铅笔"""
    s = size
    from PyQt5.QtGui import QPainterPath
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(COLORS["primary"]))
    path = QPainterPath()
    path.moveTo(int(s*0.65), int(s*0.1))
    path.lineTo(int(s*0.9), int(s*0.35))
    path.lineTo(int(s*0.35), int(s*0.9))
    path.lineTo(int(s*0.1), int(s*0.65))
    path.closeSubpath()
    painter.drawPath(path)
    painter.setBrush(QColor(COLORS["accent"]))
    tip = QPainterPath()
    tip.moveTo(int(s*0.1), int(s*0.65))
    tip.lineTo(int(s*0.35), int(s*0.9))
    tip.lineTo(int(s*0.15), int(s*0.85))
    tip.closeSubpath()
    painter.drawPath(tip)
    painter.setPen(QColor("#FFFFFF"))
    painter.setBrush(Qt.NoBrush)
    pen = painter.pen()
    pen.setWidth(int(s * 0.08))
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    painter.setPen(pen)
    check = QPainterPath()
    check.moveTo(int(s*0.3), int(s*0.45))
    check.lineTo(int(s*0.45), int(s*0.6))
    check.lineTo(int(s*0.7), int(s*0.3))
    painter.drawPath(check)


def draw_search_icon(painter, size):
    """搜索图标 - 放大镜"""
    s = size
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(COLORS["primary"]))
    painter.drawEllipse(int(s*0.15), int(s*0.1), int(s*0.5), int(s*0.5))
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawEllipse(int(s*0.22), int(s*0.17), int(s*0.36), int(s*0.36))
    pen = painter.pen()
    pen.setColor(QColor(COLORS["primary"]))
    pen.setWidth(int(s * 0.1))
    pen.setCapStyle(Qt.RoundCap)
    painter.setPen(pen)
    painter.setBrush(Qt.NoBrush)
    painter.drawLine(int(s*0.58), int(s*0.58), int(s*0.85), int(s*0.85))


def draw_stats_icon(painter, size):
    """统计图标 - 柱状图"""
    s = size
    painter.setPen(Qt.NoPen)
    bar_w = int(s * 0.15)
    gap = int(s * 0.06)
    x_start = int(s * 0.15)
    colors = [COLORS["primary_light"], COLORS["primary"], COLORS["primary_light"], COLORS["primary"]]
    heights = [0.35, 0.65, 0.5, 0.85]
    for i, (h, c) in enumerate(zip(heights, colors)):
        x = x_start + i * (bar_w + gap)
        bar_h = int(s * h)
        y = int(s * 0.85) - bar_h
        painter.setBrush(QColor(c))
        painter.drawRoundedRect(x, y, bar_w, bar_h, 3, 3)


def pixmap_rect(size):
    """返回居中矩形"""
    from PyQt5.QtCore import QRect
    return QRect(0, 0, size, size)


def get_tab_icons():
    """返回各标签页图标绘制函数"""
    return [draw_qa_icon, draw_quiz_icon, draw_search_icon, draw_stats_icon]


def get_title_font(size=40):
    """标题艺术字体"""
    f = QFont("STXingkai", size, QFont.Bold)
    f.setStyleStrategy(QFont.PreferAntialias)
    return f


def get_heading_font(size=18):
    """小标题字体"""
    f = QFont("KaiTi", size, QFont.Bold)
    f.setStyleStrategy(QFont.PreferAntialias)
    return f


def get_body_font(size=15):
    """正文字体"""
    f = QFont("Microsoft YaHei", size)
    f.setStyleStrategy(QFont.PreferAntialias)
    return f


def apply_theme(app: QApplication):
    """应用全局主题"""
    app.setStyleSheet(GLOBAL_STYLESHEET)
    app.setFont(get_body_font(15))
