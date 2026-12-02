import smtplib
from email.message import EmailMessage


def main():
    message = EmailMessage()
    message["From"] = "student@monit.test"
    message["To"] = "admin@monit.test"
    message["Subject"] = "Manual SMTP test"
    message.set_content("The local SMTP inbox is accepting messages.")

    with smtplib.SMTP("127.0.0.1", 12525, timeout=5) as smtp:
        smtp.send_message(message)

    print(f"SMTP accepted: {message['Subject']} -> {message['To']}")


if __name__ == "__main__":
    main()
