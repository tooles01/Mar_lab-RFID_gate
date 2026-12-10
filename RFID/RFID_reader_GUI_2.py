'''
RFID_reader_GUI_2.py

Converting previous functions into a GUI
Each RFID reader is read directly from its /dev/input/eventX device in its own
thread (same approach as read_RFID.py), so tags can be routed by port_name.

11/25/2026
'''

import sys, os
import select
import logging
from datetime import datetime
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from evdev import InputDevice
from list_RFID_readers import get_RFID_devices
from read_RFID import KEY_MAP, EV_KEY, KEY_PRESS   # reuse the key mapping/constants
import csv


########################################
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

def find_log_directory():
    '''
    Returns directory where log file will be stored
        data_file_directory = directory_to_save_to + "\\data_files"
    '''
    
    directory_to_save_to = os.getcwd()
    data_file_directory = os.path.join(directory_to_save_to,'data_files')
    if not os.path.exists(data_file_directory):   # If folder does not exist, create it
        logger.info('creating result file directory at %s', data_file_directory)
        os.mkdir(data_file_directory)
    
    return data_file_directory

def get_current_time():
    current_time = datetime.time(datetime.now())
    current_time_f = current_time.strftime('%H:%M:%S.%f')
    current_time_str = current_time_f[:-3]
    return current_time_str

########################################
current_date = str(datetime.date(datetime.now()))
main_datafile_directory = find_log_directory()


########################################
# PER-DEVICE READER THREAD  (based on monitor_device() in read_RFID.py)
class RFIDReaderThread(QThread):
    '''
    Reads key events from ONE RFID reader and emits (port_name, tag)
    each time the reader sends ENTER.
    '''
    tag_scanned = pyqtSignal(str,str)    # (port_name, tag)
    error       = pyqtSignal(str,str)    # (port_name, message)

    def __init__(self, device, parent=None):
        super().__init__(parent)
        self.dev_path  = device['dev_path']     # Ex: /dev/input/event17
        self.port_name = device['port_name']    # Ex: RFID_Gate_1
        self._running = True

    def stop(self):
        self._running = False

    def run(self):
        buffer = []
        try:
            dev = InputDevice(self.dev_path)
        except PermissionError:
            self.error.emit(self.port_name, f"No permission to read {self.dev_path}. Run as root.")
            return
        except FileNotFoundError:
            self.error.emit(self.port_name, f"Device {self.dev_path} not found. Was it unplugged?")
            return

        # Grab the device so its keystrokes don't also get typed into the GUI/other apps
        try:
            dev.grab()
        except OSError:
            pass

        try:
            while self._running:
                # Wait up to 0.2 s for data so stop() is checked regularly
                ready, _, _ = select.select([dev.fd], [], [], 0.2)
                if not ready:
                    continue

                for event in dev.read():
                    # Only process key-press events (not releases or repeats)
                    if event.type == EV_KEY and event.value == KEY_PRESS:
                        key_char = KEY_MAP.get(event.code, f"[code:{event.code}]")

                        if key_char == 'ENTER':
                            # ENTER signals end of RFID scan
                            if buffer:
                                self.tag_scanned.emit(self.port_name, ''.join(buffer))
                            buffer.clear()
                        elif key_char not in ('BACKSPACE', 'SPACE'):
                            buffer.append(key_char)

        except OSError as e:
            if e.strerror == 'No such device':
                self.error.emit(self.port_name, "Reader was unplugged.")
            else:
                self.error.emit(self.port_name, f"Error reading {self.dev_path}: {e}")
        finally:
            try:
                dev.ungrab()
            except OSError:
                pass
            dev.close()

########################################
# GUI
class app(QGroupBox):

    def __init__(self, port=""):
        super().__init__()
        self.port = port
        self.calibration_on = False
        self.RFID_readers = []
        self.reader_threads = []

        self.generate_ui()

    ########################################
    # CREATE GUI ELEMENTS
    def generate_ui(self):
        self.check_for_readers_wid = QPushButton("Check for connected RFID readers")
        self.check_for_readers_wid.clicked.connect(self.check_for_connected_RFID_readers)

        self.create_data_receive_box()
        self.create_datafile_box()

        layout = QVBoxLayout()
        layout.addWidget(self.check_for_readers_wid)
        layout.addWidget(self.data_receive_box)
        layout.addWidget(self.datafile_groupbox)
        self.setLayout(layout)

    def create_data_receive_box(self):
        self.data_receive_box = QGroupBox()
        self.receive_layout = QGridLayout()

        self.messages_received_display = QTextEdit(readOnly=True)
        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.messages_received_display.clear)

        # Per-gate displays (built once, here)
        self.rfid1_display = QTextEdit(readOnly=True)
        self.rfid2_display = QTextEdit(readOnly=True)
        self.receive_layout.addWidget(QLabel("RFID_Gate_1:"), 0, 0)
        self.receive_layout.addWidget(QLabel("RFID_Gate_2:"), 0, 1)
        self.receive_layout.addWidget(self.rfid1_display,     1, 0)
        self.receive_layout.addWidget(self.rfid2_display,     1, 1)

        # port_name -> display box
        self.gate_displays = {
            "RFID_Gate_1": self.rfid1_display,
            "RFID_Gate_2": self.rfid2_display,
        }

        data_receive_box_layout = QFormLayout()
        data_receive_box_layout.addRow(QLabel("Data received:"),self.clear_btn)
        data_receive_box_layout.addRow(self.messages_received_display)
        data_receive_box_layout.addRow(self.receive_layout)
        self.data_receive_box.setLayout(data_receive_box_layout)

    def create_datafile_box(self):
        self.datafile_groupbox = QGroupBox('Data File')
        
        # Get number of last datafile in the folder
        # Check what files are in this folder
        list_of_files = os.listdir(main_datafile_directory)
        list_of_files = [x for x in list_of_files if '.csv' in x]   # only get csv files
        if not list_of_files:
            self.last_datafile_number = -1  # if there are no files
        else:
            # find the number of the last data file **with today's date
            last_datafile = list_of_files[len(list_of_files)-1]

            # get the date
            idx_first_underscore = last_datafile.find('_')
            last_datafile_date = last_datafile[0:idx_first_underscore]
            # if it is today's date: find the last datafile number
            if last_datafile_date == current_date:
                # get the number after 'datafile'
                idx_datafile = last_datafile.rfind('datafile')
                idx_next_underscore = last_datafile.find('_', idx_datafile, len(last_datafile))
                idx_nextnext_underscore = last_datafile.find('_', idx_next_underscore+1, len(last_datafile))
                idx_nextnext_period = last_datafile.find('.', idx_next_underscore+1, len(last_datafile))
                # Filter out "not found" (-1) results, then take the smallest index
                candidates = [i for i in (idx_nextnext_underscore,idx_nextnext_period) if i != -1]
                result = min(candidates) if candidates else -1
                last_datafile_num = last_datafile[idx_next_underscore+1:result]
                try:
                    self.last_datafile_number = int(last_datafile_num)
                except ValueError as err:
                    logger.debug('No number entered for last datafile') # TODO 10/26/2026 FIX
                    self.last_datafile_number = -1
            # if not: set the number to 0
            else:
                self.last_datafile_number = -1
        
        # Create datafile name
        self.this_datafile_number = self.last_datafile_number + 1
        self.this_datafile_number_padded = str(self.this_datafile_number).zfill(2) # zero pad
        data_file_name = current_date + '_RFID_' + self.this_datafile_number_padded
        
        # GUI FEATURES
        self.data_file_name_lineEdit = QLineEdit(text=data_file_name)
        self.data_file_textedit = QTextEdit(readOnly=True)
        self.data_file_dir_lineEdit = QLineEdit(text=main_datafile_directory,readOnly=True)
        self.data_file_notes_wid = QLineEdit()
        
        # BUTTONS
        self.begin_record_btn = QPushButton(text='Create File && Begin Recording',checkable=True)
        self.begin_record_btn.clicked.connect(self.begin_record_btn_clicked)
        self.end_record_btn = QPushButton(text='End Recording',checkable=True)
        self.end_record_btn.clicked.connect(self.end_recording)
        self.end_record_btn.setEnabled(False)
        
        record_layout = QHBoxLayout()
        record_layout.addWidget(self.begin_record_btn)
        record_layout.addWidget(self.end_record_btn)
        
        # LAYOUT
        layout = QFormLayout()
        layout.addRow(QLabel('Directory:'),self.data_file_dir_lineEdit)
        layout.addRow(QLabel('File Name:'),self.data_file_name_lineEdit)
        layout.addRow(QLabel('~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~'))
        layout.addRow(QLabel('Notes:'),self.data_file_notes_wid)
        layout.addRow(QLabel('~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~'))
        layout.addRow(record_layout)
        layout.addRow(self.data_file_textedit)
        self.datafile_groupbox.setLayout(layout)


    ########################################
    # RFID FUNCTIONS
    def check_for_connected_RFID_readers(self):
        logger.debug("Scanning for connected RFID readers...")
        self.stop_reader_threads()          # don't start duplicate threads on a 2nd click
        self.RFID_readers = get_RFID_devices()

        if not self.RFID_readers:
            logger.warning("No RFID readers found.")
            return

        '''Print info about each reader'''
        self.messages_received_display.append(f"Identified {len(self.RFID_readers)} RFID reader(s), Connected to ports:")
        logger.info(f"Identified {len(self.RFID_readers)} RFID reader(s), Connected to ports:")
        for device in self.RFID_readers:
            self.messages_received_display.append(f"  -->  {device.get('port_name')}  ({device.get('dev_path')})")
            logger.info(f"  -->  {device.get('port_name')}  ({device.get('dev_path')})")
        self.messages_received_display.append("=" * 60)
        logger.info("=" * 60)
        logger.info("Monitoring for keyboard events...")

        # Start one reader thread per device
        for device in self.RFID_readers:
            t = RFIDReaderThread(device, self)
            t.tag_scanned.connect(self.on_tag_scanned)   # queued to the GUI thread automatically
            t.error.connect(self.on_reader_error)
            t.start()
            self.reader_threads.append(t)

        self.messages_received_display.append("<i>Listening for RFID scans...</i>")

    def on_tag_scanned(self, port_name, data):
        '''Called (in the GUI thread) each time a full tag is received.'''
        timestamp = datetime.now().strftime('%H:%M:%S')
        logger.info(f"Tag received from {port_name}: {data}")
        self.messages_received_display.append(f"[{timestamp}]  {port_name}: {data}")

        display = self.gate_displays.get(port_name)
        if display is not None:
            display.append(f"[{timestamp}]  {data}")
        else:
            logger.warning(f"No display box for port '{port_name}'")

        # if recording is ON: write to datafile
        if self.begin_record_btn.isChecked():
            current_time = get_current_time()
            write_to_file = current_time,port_name,data
            with open(self.datafile_dir,'a',newline='') as f:
                writer = csv.writer(f,delimiter=',')
                writer.writerow(write_to_file)
            display_to_box = str(write_to_file)
            self.data_file_textedit.append(display_to_box[1:-1])

    def on_reader_error(self, port_name, message):
        logger.error(f"{port_name}: {message}")
        self.messages_received_display.append(f"<b>{port_name}:</b> {message}")

    def stop_reader_threads(self):
        for t in self.reader_threads:
            t.stop()
        for t in self.reader_threads:
            t.wait(1000)
        self.reader_threads = []

    def closeEvent(self, event):
        self.stop_reader_threads()
        super().closeEvent(event)

    
    ########################################
    # RECORD DATA
    def begin_record_btn_clicked(self):
        # Record button was checked- Begin Recording
        if self.begin_record_btn.isChecked() == True:
            logger.debug('begin record button clicked')
            self.begin_record_btn.setText('Pause Recording')
            self.end_record_btn.setEnabled(True)
            
            # Get file name & directory from GUI
            datafile_name = self.data_file_name_lineEdit.text()
            self.datafile_dir = os.path.join(self.data_file_dir_lineEdit.text(),f"{datafile_name}.csv")
            
            # If directory does not already exist: Create it
            if not os.path.exists(self.data_file_dir_lineEdit.text()):
                os.makedirs(self.data_file_dir_lineEdit.text(), exist_ok=True)
                #os.mkdir(self.data_file_dir_lineEdit.text())
                logger.debug('created folder at %s', self.data_file_dir_lineEdit.text())
            
            # If file does not already exist: Create it & write header
            if not os.path.exists(self.datafile_dir):
                logger.info('Creating new file: %s (%s)', datafile_name, self.datafile_dir)
                File = datafile_name, ' '
                file_created_time = get_current_time()
                file_created_time = file_created_time[:-4]
                Time = 'File Created: ', str(current_date + ' ' + file_created_time)
                # Write file header
                with open(self.datafile_dir,'a',newline='') as f:
                    writer = csv.writer(f,delimiter=',')
                    writer.writerow(File)
                    writer.writerow(Time)
                # Display (for the user)
                self.data_file_textedit.append(datafile_name)
                self.data_file_textedit.append('File Created: ' + str(current_date + ' ' + file_created_time))

                # Write notes to file
                self.this_file_notes = self.data_file_notes_wid.text()
                notes_line_header = 'Notes: ', self.this_file_notes
                with open(self.datafile_dir,'a',newline='') as f:
                    writer = csv.writer(f,delimiter=',')
                    writer.writerow(notes_line_header)
                self.data_file_textedit.append('Notes: ' + self.this_file_notes)
                
                # Write variable headers to file
                DataHead = 'Time','Instrument','Unit','Value'
                with open(self.datafile_dir,'a',newline='') as f:
                    writer = csv.writer(f,delimiter=',')
                    writer.writerow("")
                    writer.writerow("")
                    writer.writerow(DataHead)
            
            # If file already exists
            else:
                logger.warning('File already exists: resuming recording to %s',self.datafile_dir)
        # Record button was unchecked - Pause Recording
        else:
            logger.info('Recording paused')
            self.begin_record_btn.setText('Resume Recording')

    def end_recording(self):
        logger.info('Ended recording to file: %s', self.data_file_name_lineEdit.text())        
        
        self.last_datafile_number = self.this_datafile_number + 1
        
        # update file number in box
        self.this_datafile_number = self.this_datafile_number + 1
        self.this_datafile_number_padded = str(self.this_datafile_number).zfill(2) # zero pad
        data_file_name = current_date + '_datafile_' + self.this_datafile_number_padded
        self.data_file_name_lineEdit.setText(data_file_name)

        self.begin_record_btn.setText('Create File && Begin Recording')
        self.begin_record_btn.setChecked(False)
        self.end_record_btn.setChecked(False)
        self.end_record_btn.setEnabled(False)
        self.data_file_textedit.clear() 


if __name__ == "__main__":
    app1 = QApplication(sys.argv)
    theWindow = app()
    theWindow.show()
    theWindow.setWindowTitle('RFID test GUI')
    sys.exit(app1.exec_())