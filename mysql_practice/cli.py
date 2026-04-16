from __future__ import annotations

from getpass import getpass

from .config import ConnectionConfig, get_app_dir, load_connection_config, save_connection_config
from .db import DatabaseConnectionError, DatabaseManager, DependencyMissingError
from .grader import QueryGrader, UnsafeQueryError
from .progress_store import ProgressStore
from .question_store import Question, QuestionStore


class MySQLPracticeCLI:
    def __init__(self) -> None:
        self.question_store = QuestionStore()
        self.progress_store = ProgressStore()
        self.config = load_connection_config()
        self.db_manager: DatabaseManager | None = None
        self.grader: QueryGrader | None = None
        self._refresh_db_manager()

    def _refresh_db_manager(self) -> None:
        if not self.config:
            self.db_manager = None
            self.grader = None
            return

        try:
            self.db_manager = DatabaseManager(self.config)
            self.grader = QueryGrader(self.db_manager)
        except DependencyMissingError:
            self.db_manager = None
            self.grader = None

    def run(self) -> int:
        self._print_header()
        self._show_environment_notice()

        while True:
            print("\n=== メインメニュー ===")
            print("1. 学習開始")
            print("2. 問題一覧")
            print("3. 進捗確認")
            print("4. 接続設定")
            print("5. 練習DB再作成")
            print("0. 終了")

            choice = input("番号を選んでください: ").strip()
            if choice == "1":
                self.start_practice()
            elif choice == "2":
                self.show_questions()
            elif choice == "3":
                self.show_progress()
            elif choice == "4":
                self.configure_connection()
            elif choice == "5":
                self.recreate_database()
            elif choice == "0":
                print("終了します。")
                return 0
            else:
                print("無効な入力です。")

    def _print_header(self) -> None:
        print("MySQL Practice CLI")
        print(f"設定保存先: {get_app_dir()}")

    def _show_environment_notice(self) -> None:
        if not self.config:
            print("接続設定がありません。まずは接続設定を行ってください。")
            return

        try:
            manager = DatabaseManager(self.config)
            manager.test_connection()
            exists = manager.practice_database_exists()
            if exists:
                print("MySQL接続を確認しました。練習DBは利用可能です。")
            else:
                print("MySQL接続は成功しましたが、練習DBがまだありません。メニューの「練習DB再作成」で作成してください。")
        except DependencyMissingError as exc:
            print(str(exc))
        except DatabaseConnectionError as exc:
            print(str(exc))

    def _require_db(self) -> bool:
        if not self.config:
            print("接続設定がありません。先に接続設定を行ってください。")
            return False

        try:
            self._refresh_db_manager()
            if not self.db_manager or not self.grader:
                raise DependencyMissingError(
                    "mysql-connector-python が見つかりません。`python -m pip install -r requirements.txt` を実行してください。"
                )
            self.db_manager.test_connection()
            if not self.db_manager.practice_database_exists():
                print("練習DBがありません。メニューの「練習DB再作成」を先に実行してください。")
                return False
            return True
        except (DependencyMissingError, DatabaseConnectionError) as exc:
            print(str(exc))
            return False

    def configure_connection(self) -> None:
        print("\n=== 接続設定 ===")
        current = self.config

        host = self._prompt("host", current.host if current else "127.0.0.1")
        port_text = self._prompt("port", str(current.port) if current else "3306")
        user = self._prompt("user", current.user if current else "root")
        database = self._prompt("練習用データベース名", current.database if current else "mysql_practice_lab")

        password_prompt = "password"
        if current:
            password_prompt += " (変更しない場合は空Enter)"
        password = getpass(f"{password_prompt}: ")
        if not password and current:
            password = current.password

        try:
            port = int(port_text)
        except ValueError:
            print("port は数値で入力してください。")
            return

        config = ConnectionConfig(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
        )

        try:
            DatabaseManager(config).test_connection()
        except (DependencyMissingError, DatabaseConnectionError) as exc:
            print(str(exc))
            return

        save_connection_config(config)
        self.config = config
        self._refresh_db_manager()
        print("接続設定を保存しました。")

    def recreate_database(self) -> None:
        if not self.config:
            print("先に接続設定を行ってください。")
            return

        answer = input(
            f"{self.config.database} を作り直します。既存データは消えます。続行する場合は YES と入力: "
        ).strip()
        if answer != "YES":
            print("キャンセルしました。")
            return

        try:
            DatabaseManager(self.config).recreate_practice_database()
            print("練習DBを再作成しました。")
        except (DependencyMissingError, DatabaseConnectionError) as exc:
            print(str(exc))

    def show_questions(self) -> None:
        print("\n=== 問題一覧 ===")
        for question in self.question_store.all_questions():
            progress = self.progress_store.get(question.question_id)
            status = "正解済み" if progress.solved else "未達成"
            print(f"[{question.category}] {question.question_id}: {question.title} ({status}, 試行 {progress.attempts} 回)")

    def show_progress(self) -> None:
        print("\n=== 進捗確認 ===")
        summary = self.progress_store.summary_by_category(self.question_store.all_questions())
        for category, stats in summary.items():
            print(f"{category}: {stats['solved']} / {stats['total']} 問 正解")

        total_questions = len(self.question_store.all_questions())
        solved_count = sum(
            1
            for question in self.question_store.all_questions()
            if self.progress_store.get(question.question_id).solved
        )
        print(f"全体: {solved_count} / {total_questions} 問 正解")

    def start_practice(self) -> None:
        if not self._require_db():
            return

        categories = self.question_store.categories()
        print("\n=== 学習開始 ===")
        print("0. すべて")
        for index, category in enumerate(categories, start=1):
            print(f"{index}. {category}")

        category_choice = input("分野を選んでください: ").strip()
        if category_choice == "0":
            questions = self.question_store.all_questions()
        else:
            try:
                selected_category = categories[int(category_choice) - 1]
            except (ValueError, IndexError):
                print("無効な入力です。")
                return
            questions = self.question_store.by_category(selected_category)

        if not questions:
            print("問題が見つかりません。")
            return

        unsolved = [question for question in questions if not self.progress_store.get(question.question_id).solved]
        target = unsolved[0] if unsolved else questions[0]
        self._run_question(target)

    def _run_question(self, question: Question) -> None:
        assert self.grader is not None

        print("\n=== 問題 ===")
        print(f"ID: {question.question_id}")
        print(f"分野: {question.category}")
        print(f"タイトル: {question.title}")
        print(question.prompt)
        print(f"期待する結果: {question.expected_result}")
        print("SQLを入力してください。入力を終えたら単独で END と入力します。")

        user_sql = self._read_multiline_sql()
        if not user_sql.strip():
            print("SQLが空です。")
            return

        try:
            result = self.grader.grade(user_sql, question.answer_sql)
            self.progress_store.record_attempt(question.question_id, result.is_correct)
            print(result.message)
            if result.is_correct:
                return

            print("必要ならヒントを確認してください。")
            reveal = input("ヒントを見る場合は H、正解SQLを見る場合は A、それ以外は Enter: ").strip().upper()
            if reveal == "H":
                print(f"ヒント: {question.hint}")
            elif reveal == "A":
                print("=== 正解SQL ===")
                print(question.answer_sql)
        except UnsafeQueryError as exc:
            print(str(exc))
        except DatabaseConnectionError as exc:
            print(str(exc))

    @staticmethod
    def _prompt(label: str, default: str) -> str:
        value = input(f"{label} [{default}]: ").strip()
        return value or default

    @staticmethod
    def _read_multiline_sql() -> str:
        lines: list[str] = []
        while True:
            line = input("SQL> ")
            if line.strip().upper() == "END":
                break
            lines.append(line)
        return "\n".join(lines).strip()
