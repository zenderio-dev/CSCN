import mailbox
import signal
from email import policy
from email.parser import BytesParser
from pathlib import Path

from aiosmtpd.controller import Controller


RECIPIENT = "admin@monit.test"
INBOX = Path("/opt/monit-cscn/inbox")


class AdminInbox:
    def __init__(self):
        self.maildir = mailbox.Maildir(str(INBOX))

    async def handle_DATA(self, server, session, envelope):
        if envelope.rcpt_tos != [RECIPIENT]:
            return "550 Recipient unknown"

        content = envelope.original_content
        message = BytesParser(policy=policy.default).parsebytes(content)
        self.maildir.add(content)
        print(f"SMTP delivered to {RECIPIENT} | {message['Subject']}", flush=True)
        return "250 Delivered to local inbox"


def main():
    controller = Controller(AdminInbox(), hostname="127.0.0.1", port=12525)
    controller.start()
    try:
        signal.pause()
    finally:
        controller.stop()


if __name__ == "__main__":
    main()
