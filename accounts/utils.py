import threading
from django.core.mail import EmailMessage
from django.contrib.auth.tokens import default_token_generator

class EmailThread(threading.Thread):
    def __init__(self, email_message):
        self.email_message = email_message
        threading.Thread.__init__(self)
        self.daemon = True

    def run(self):
        try:
            self.email_message.send(fail_silently=False)
        except Exception as e:
            # Catch SMTP / network connection errors gracefully in background thread
            print(f"[Threaded Mailbox Notice] Email delivery failed: {e}")

def send_activation_email(user, request):
    token = default_token_generator.make_token(user)
    activation_link = f"http://{request.get_host()}/activate/{user.pk}/{token}/"
    
    subject = "Activate your Account"
    body = f"Hi {user.first_name or 'there'},\n\nPlease click the link to activate your account:\n{activation_link}\n\nThank you!"
    
    email = EmailMessage(subject, body, to=[user.email])
    EmailThread(email).start()
