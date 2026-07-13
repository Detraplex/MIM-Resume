#as the title suggests, this is a simple flask webserver
#this implimentation does not include rhobust error handling


import _thread
import logging
import socket
from typing import Callable
from pathlib import Path

import config

log = logging.Logger(__name__)
logging.basicConfig(format="%(levelname)s:%(message)s", level=logging.info)

# http resp codes start

STATUS_OK = "HTTP/1.1 200 OK\n\n"
STATUS_FORBIDDEN = "HTTP/1.1 403 Forbidden\n\n"
STATUS_NOT_FOUND = "HTTP/1.1 404 Not Found\n\n"
STATUS_UNKNOWN_FORMAT = "HTTP/1.1 404 Unknown Format\n\n"
STATUS_NOT_IMPLAMENTED = "HTTP/1.1 401 Not Implamented\n\n"

# http resp codes end

def listen(port: int):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM) #streaming socket
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) ## Reuse addr if prev bind
    server_socket.bind(("", port)) #bind to port
    server_socket.listen(1) #TODO: add multi socket listening
    return server_socket

def serv(sock: socket.socket, func: Callable[[socket], None]):
    while True:
        log.info("Attempting connection on socket {}".format(sock))
        client_socket, _ = sock.accept()
        _thread.start_new_thread(func, (client_socket,))

def respond(sock: socket.socket):
    request = sock.recv(1024)
    request = str(request, encoding="utf-8", errors="strict")
    log.info("Request Recived")
    log.info("Request: {}\n".format(request))

    parts = request.split()
    if len(parts) > 1 and parts[0] == "GET":
        transmit(STATUS_OK, sock)
        handle(request, sock)
    else:
        log.info("unhandled req: {}".format(request))
        transmit(STATUS_NOT_IMPLAMENTED, sock)
    
    sock.shutdown(socket.SHUT_RDWR)
    sock.close()

def transmit(msg:str, sock:socket.socket):
    sent = 0
    while sent < len(msg):
        buff = bytes(msg[sent:], encoding="utf-8")
        sent += sock.send(buff)

def handle(req: str, sock:socket.socket):
    log.info("Resolving Req: {}".format(req))
    log.debug("Checking path")
    if test_okay(req, sock):
        log.debug("Correct path format")
        log.debug("passing req")
        pages(req.split()[1], path(), sock)
    else:
        transmit(STATUS_FORBIDDEN, sock)

def test_okay(req, sock: socket.socket):
    for forb in ["..", "//","~"]:
        if forb in req:
            log.debug("incorrect path format")
            return False
        else:
            continue
    else:
        return True

def pages(req, full_path, sock:socket.socket):
    path_end = req.split(".")
    if path_end[0] == '/':
        log.info("Page Index Requested")
        transmit("Index", sock)
    if path_end[1] in ["html","css"]:
        end_path = req.split("/")[1]
        source_path = full_path + "/" + end_path
        try:
            log.debug("transmiting information from: {}".format(end_path))
            with open(source_path, "r", encoding="utf-8") as source:
                for line in source:
                    transmit(line.strip(), sock)
        except FileNotFoundError as file:
            log.error("File not found: {}".format(file))
            return transmit(STATUS_NOT_FOUND, sock)
        except Exception as e:
            log.error("unexpected error: {}".format(e))
    else:
        log.error("File not found: {}".format(STATUS_NOT_FOUND))
        return transmit(STATUS_UNKNOWN_FORMAT, sock)

###
#
# run form cmd line
#
###

def get_options():
    """
    Options from command line or configuration file.
    Returns namespace object with option value for port
    """
    # Defaults from configuration files;
    #   on conflict, the last value read has precedence
    options = config.configuration()
    # We want: PORT, DOCROOT, possibly LOGGING

    if options.PORT <= 1000:
        log.warning("Port {} selected. Ports 0..1000 are reserved by the operating system".format(options.port))

    return options


def main():
    options = get_options()
    port = options.PORT
    if options.DEBUG:
        log.setLevel(logging.DEBUG)
    sock = listen(port)
    log.info("Listening on port {}".format(port))
    log.info("Socket is {}".format(sock))
    serv(sock, respond)

def path():
    try:
        options = config.configuration()
        if not options.DOCROOT:
            log.error("Document root must be specified in configuration file or on command line")
            return
        source_path = Path(options.DOCROOT)
        log.debug("Returning root path")
        return str(source_path)
    except Exception as e:
        log.error("unexpoected error: {}".format(e))
        return    

if __name__ == "__main__":
    main()