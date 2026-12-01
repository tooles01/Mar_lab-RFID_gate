'''
RFID_reader_GUI


Converting previous functions into a GUI



11/25/2026
'''

import sys
import logging
from PyQt5.QtWidgets import *
from list_RFID_readers import get_RFID_devices

def create_console_handler():    
    console_handler_formatter = logging.Formatter('%(asctime)s : %(name)-14s :%(levelname)-8s: %(message)s',datefmt='%H:%M:%S')
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(console_handler_formatter)
    
    return console_handler

########################################
# CREATE LOGGER
logger = logging.getLogger(name='load cell')
logger.setLevel(logging.DEBUG)
logger.propagate = False        # removes duplicate log messages
console_handler = create_console_handler()
logger.addHandler(console_handler)



class app(QGroupBox):
    def __init__(self, port=""):
        super().__init__()
        self.port = port
        self.calibration_on = False

        self.generate_ui()
        

    def generate_ui(self):
        self.check_for_readers_wid = QPushButton("Check for connected RFID readers")
        self.check_for_readers_wid.clicked.connect(self.check_for_connected_RFID_readers)

        self.create_data_receive_box()

        layout = QGridLayout()
        layout.addWidget(self.check_for_readers_wid,    0,0)
        layout.addWidget(self.data_receive_box,         0,1)
        self.setLayout(layout)

    def create_data_receive_box(self):
        self.data_receive_box = QGroupBox()

        self.messages_received_display = QTextEdit(readOnly=True)
        self.clear_btn = QPushButton("Clear")

        data_receive_box_layout = QFormLayout()
        data_receive_box_layout.addRow(QLabel("Data received:"),self.clear_btn)
        data_receive_box_layout.addRow(self.messages_received_display)
        self.data_receive_box.setLayout(data_receive_box_layout)

    def check_for_connected_RFID_readers(self):
        logger.debug("Scanning for connected RFID readers...\n")
        RFID_readers = get_RFID_devices()

        if RFID_readers:
            '''Print info about each reader'''
            logger.info(f"Identified {len(RFID_readers)} RFID reader(s), Connected to ports:")
            for device in RFID_readers:
                logger.info(f"  -->  {device.get('port_name')}")
            logger.info("=" * 60)
            logger.info("\nMonitoring for keyboard events... (Ctrl+C to stop)")
            logger.info("\n")

        # 11/25/2026: keep going from here



if __name__ == "__main__":
    app1 = QApplication(sys.argv)
    theWindow = app()
    theWindow.show()
    theWindow.setWindowTitle('RFID test GUI')
    sys.exit(app1.exec_())