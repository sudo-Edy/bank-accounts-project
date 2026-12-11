from logic import *


def main()-> None:
    """Function to start the app and show the bank window"""
    application = QApplication([])
    window = Logic()
    window.show()
    # keeps the window running until it's closed
    application.exec()


if __name__ == "__main__":
    main()
