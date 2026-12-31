"""Send two test utterances only to OSC In DAT UDP 9001."""
import socket
import time

def pad(s):
    data = s.encode('utf-8') + b'\0'
    return data + (b'\0' * (-len(data) % 4))

def send(address, speech):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.sendto(pad(address) + pad(',s') + pad(speech), ('127.0.0.1', 9001))

if __name__ == '__main__':
    send('/voice1_speech_text', 'To jest pierwsza wypowiedź testowa.')
    time.sleep(1)
    send('/voice15_speech_text', 'To jest piętnasta wypowiedź testowa.')
    print('Sent exactly TWO spoken-text messages; no idle, speaking or empty events.')
