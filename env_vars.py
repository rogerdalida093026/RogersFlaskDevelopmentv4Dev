import os

#from flask project
mail_username = os.environ.get('MAIL_USERNAME')
mail_password = os.environ.get('MAIL_PASSWORD')
mail_default_sender = os.environ.get("MAIL_DEFAULT_SENDER")

print('MAIL_USERNAME='+mail_username)
print('MAIL_PASSWORD='+mail_password)
print('MAIL_DEFAULT_SENDER='+mail_default_sender)

