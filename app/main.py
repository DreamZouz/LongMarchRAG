import sys
from PyQt5.QtWidgets import QApplication
from app.gui.main_window import MainWindow
from app.gui.qa_widget import QAWidget
from app.gui.quiz_widget import QuizWidget
from app.gui.search_widget import SearchWidget
from app.gui.stats_widget import StatsWidget
from app.models.database import VectorDatabase, LearningDatabase
from app.core.retriever import Retriever
from app.core.generator import AnswerGenerator
from config.settings import CHROMA_DB_PATH, COLLECTION_NAME, SQLITE_DB_PATH

class LongMarchApp:
    """长征知识问答系统应用"""

    def __init__(self):
        self.db = None
        self.learning_db = None
        self.retriever = None
        self.generator = None
        self.main_window = None

    def initialize(self):
        """初始化应用"""
        print("正在初始化应用...")

        print("加载向量数据库...")
        self.db = VectorDatabase(CHROMA_DB_PATH, COLLECTION_NAME)

        print("初始化学习数据库...")
        self.learning_db = LearningDatabase(SQLITE_DB_PATH)

        self.retriever = Retriever(self.db)
        self.generator = AnswerGenerator()

        print("应用初始化完成")

    def run(self):
        """运行应用"""
        app = QApplication(sys.argv)

        qa_widget = QAWidget(self.retriever, self.generator, self.learning_db)
        quiz_widget = QuizWidget(self.db, self.learning_db)
        search_widget = SearchWidget(self.retriever)
        stats_widget = StatsWidget(self.learning_db)

        self.main_window = MainWindow(qa_widget, quiz_widget, search_widget, stats_widget)
        self.main_window.show()

        sys.exit(app.exec_())

def main():
    """主函数"""
    app = LongMarchApp()
    app.initialize()
    app.run()

if __name__ == "__main__":
    main()
