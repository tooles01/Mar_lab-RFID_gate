'''
RFID_reader_GUI

Converting previous functions into a GUI


11/25/2026
'''

import sys
import logging
from datetime import datetime
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QObject, QEvent, QTimer, pyqtSignal
from list_RFID_readers import get_RFID_devices

def create_console_handler():
    console_handler_formatter = logging.Formatter('%(asctime)s : %(name)-14s :%(levelname)-8s: %(message)s', datefmt='%H:%M:%S')
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(console_handler_formatter)

    return console_handler

########################################
# CREATE LOGGER
logger = logging.getLogger(name='RFID reader')
logger.setLevel(logging.DEBUG)
logger.propagate = False        # removes duplicate log messages
console_handler = create_console_handler()
logger.addHandler(console_handler)


########################################
# KEYBOARD-EMULATOR LISTENER
class RFIDKeyboardListener(QObject):
    '''
    Catches key presses for the whole application and groups them into tag strings.
    A tag ends when the reader sends Enter/Return, or when no new character
    arrives for `timeout_ms` (for readers that don't send Enter).
    '''
    tag_scanned = pyqtSignal(str)

    def __init__(self, parent=None, timeout_ms=100):
        super().__init__(parent)
        self.enabled = False
        self.buffer = ""
        self.timeout_ms = timeout_ms

        self.flush_timer = QTimer(self)
        self.flush_timer.setSingleShot(True)
        self.flush_timer.timeout.connect(self._flush)

    def eventFilter(self, obj, event):
        if self.enabled and event.type() == QEvent.KeyPress and not event.isAutoRepeat():
            if event.key() in (Qt.Key_Return, Qt.Key_Enter):
                self._flush()
                return True                      # consume the key

            text = event.text()
            if text and text.isprintable():
                self.buffer += text
                self.flush_timer.start(self.timeout_ms)   # restart the timeout
                return True                      # consume the key

        return super().eventFilter(obj, event)

    def _flush(self):
        self.flush_timer.stop()
        data = self.buffer.strip()
        self.buffer = ""
        if data:
            self.tag_scanned.emit(data)

class app(QGroupBox):

    def __init__(self, port=""):
        super().__init__()
        self.port = port
        self.calibration_on = False

        # Listener for keystrokes from the RFID reader
        self.rfid_listener = RFIDKeyboardListener(self)
        self.rfid_listener.tag_scanned.connect(self.on_tag_scanned)
        QApplication.instance().installEventFilter(self.rfid_listener)

        self.generate_ui()


    def generate_ui(self):
        self.check_for_readers_wid = QPushButton("Check for connected RFID readers")
        self.check_for_readers_wid.clicked.connect(self.check_for_connected_RFID_readers)

        self.create_data_receive_box()

        layout = QVBoxLayout()
        layout.addWidget(self.check_for_readers_wid)
        layout.addWidget(self.data_receive_box)
        self.setLayout(layout)

    def create_data_receive_box(self):
        self.data_receive_box = QGroupBox()
        self.receive_layout = QGridLayout()

        self.messages_received_display = QTextEdit(readOnly=True)
        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.messages_received_display.clear)

        data_receive_box_layout = QFormLayout()
        data_receive_box_layout.addRow(QLabel("Data received:"),self.clear_btn)
        data_receive_box_layout.addRow(self.messages_received_display)
        data_receive_box_layout.addRow(self.receive_layout)
        self.data_receive_box.setLayout(data_receive_box_layout)

    def check_for_connected_RFID_readers(self):
        logger.debug("Scanning for connected RFID readers...")
        self.RFID_readers = get_RFID_devices()

        if self.RFID_readers:
            '''Print info about each reader'''
            logger.info(f"Identified {len(self.RFID_readers)} RFID reader(s), Connected to ports:")
            for device in self.RFID_readers:
                logger.info(f"  -->  {device.get('port_name')}")
            logger.info("=" * 60)
            logger.info("Monitoring for keyboard events...")

            # Start capturing reader keystrokes
            self.rfid_listener.enabled = True
            self.messages_received_display.append("<i>Listening for RFID scans...</i>")
        else:
            logger.warning("No RFID readers found.")
            self.rfid_listener.enabled = False

        self.update_GUI()

        # TODO after this: make display boxes for each available RFID reader

    def update_GUI(self):
        # update GUI with the number of display boxes for the number of RFID readers connected
        # temp: just do 2
        
        self.rfid1_display = QTextEdit(readOnly=True)
        self.rfid2_display = QTextEdit(readOnly=True)
        
        #self.receive_layout = QGridLayout()
        self.receive_layout.addWidget(QLabel("RFID_Gate_1:"), 0,0)    # TODO make the label = the gate that it is connected to (in config file)
        self.receive_layout.addWidget(QLabel("RFID_Gate_2:"), 0,1)
        self.receive_layout.addWidget(self.rfid1_display,        1,0)
        self.receive_layout.addWidget(self.rfid2_display,        1,1)
        
        #self.data_receive_box.setLayout(receive_layout)

    def on_tag_scanned(self, data):
        '''Called each time a full tag has been received from the reader.'''
        # TODO separate where it goes by which reader it came from
        timestamp = datetime.now().strftime('%H:%M:%S')
        logger.info(f"Tag received: {data}")
        self.messages_received_display.append(f"[{timestamp}]  {data}")


# TODO add a way to stop monitoring for events
# TODO separate display box for the other gate
# TODO separate boxes for however many gates are detected

if __name__ == "__main__":
    app1 = QApplication(sys.argv)
    theWindow = app()
    theWindow.show()
    theWindow.setWindowTitle('RFID test GUI')
    sys.exit(app1.exec_())