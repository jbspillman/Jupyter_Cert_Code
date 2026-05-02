# Security Event Monitoring
from exec_logger import title_large , title_small
from exec_syslog import UDPSyslogServer, TCPSyslogServer, SyslogCapture, setup_syslogger
from exec_secrets import get_creds
from exec_api import API_Connection_Manager
from exec_ssh import SSHClient
from datetime import datetime
import socket
import threading
import json
import time
import os


# Solid lines
lines_80 = '-' * 80   # ---------------
dashd_80 = '─' * 80   # ───────────────
equal_80 = '=' * 80   # ===============
stars_80 = '*' * 80   # ***************
stars_25 = '*' * 25   # ***************
equal_25 = '=' * 25   # ===============

# Dividers
thick  = '▓' * 80     # ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
medium = '▒' * 80     # ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
light  = '░' * 80     # ░░░░░░░░░░░░░░░░░░░░


def start_syslog_server(port=55514, output=None):
    logger = setup_syslogger(verbose=False, silent=True)  # silent=True suppresses console
    capture = SyslogCapture(output or "syslog_capture.log", logger)

    udp = UDPSyslogServer("0.0.0.0", port, capture)
    # tcp = TCPSyslogServer("0.0.0.0", port, capture)

    threading.Thread(target=udp.serve_forever, daemon=True).start()
    # threading.Thread(target=tcp.serve_forever, daemon=True).start()
    return udp, capture

def stop_syslog_server(udp, capture):
    udp.shutdown()
    # tcp.shutdown()
    capture.summary()
    capture.close()


def onefs_sem_suite(log, vendor_software):
    log.divider()
    stitle_str = f'{vendor_software} : Security Event Monitoring Tests Starting'
    title_small(log, stitle_str)
    log.divider()
    all_results = []  # This will store results of all tests for all mounts for later reporting and analysis
    
    
    ''' add the event forwarding '''
    port_number = 55514
    # configure_onefs_event_forwarding(log, port_number)

    ''' start the syslog captures '''
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')

    log_file = f"{ts}_onefs_sem.log"
    log_file = f'test_syslog.log'
    syslog_server_output = os.path.join('logs', log_file)
    if os.path.exists(syslog_server_output):
        os.remove(syslog_server_output)

    udp, capture = start_syslog_server(port=port_number, output=syslog_server_output)
    log.step(f'Started Syslog Captures on Port: {port_number}')
    log.divider()

    #test_ssh_login_capture(log, all_results)


    ''' remove the event forwarding '''
    # remove_ontap_event_forwarding(log, port_number)
    # time.sleep(5)
    
    ''' stop the syslog captures '''
    # log.divider()
    # stop_syslog_server(udp, capture)
    # log.step('Shutdown Syslog Captures')


