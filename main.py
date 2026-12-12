#инициализация БД и окно входа
from database.db import init_db
from ui.login_window import LoginWindow
from ui.main_window import MainWindow


def main():
    init_db()

    def on_login_success(user_rec):
        MainWindow(user_rec).mainloop()

    LoginWindow(on_login_success).mainloop()


if __name__ == "__main__":
    main()