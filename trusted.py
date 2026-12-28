"""One optional contact per Windows user. No incident content is stored."""
import json
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import quote

SUBJECT = 'Can you call me?'
TOPICS = {
    'money': 'Someone asked me to move money.',
    'family': 'I got a request about a family emergency.',
    'popup': 'A warning on my screen wants me to call a number.',
    'code': 'Someone asked for a security code.',
    'control': 'Someone asked to control my computer.',
    'gift': 'Someone asked me to pay with gift cards.',
    'scan': 'I received a message or link I am unsure about.',
    'phone': 'I received an unexpected call.',
}


def request_text(topic):
    return TOPICS.get(topic, 'I could use a second opinion.') + (
        ' Could you call me on my usual number and help me check?')


def validate(name='', phone='', email=''):
    fields = (name, phone, email)
    if not all(isinstance(v, str) for v in fields):
        raise ValueError('Check the contact details.')
    name, phone, email = (v.strip() for v in fields)
    if not 1 <= len(name) <= 24 or not all(c.isalpha() or c in " .'-’" for c in name):
        raise ValueError('Enter a short name, up to 24 letters.')
    if not phone and not email:
        raise ValueError('Add a phone number or email address.')
    if phone and (not re.fullmatch(r'\+?[0-9 ().-]{7,24}', phone)
                  or not 7 <= sum(c.isdigit() for c in phone) <= 15):
        raise ValueError('Check the phone number, including area code.')
    if email and (len(email) > 100 or '..' in email or not re.fullmatch(
            r'[a-zA-Z0-9_+.-]+@(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,63}', email)):
        raise ValueError('Check the email address. Enter just one address.')
    return dict(name=name, phone=phone, email=email)


def draft_uri(address, topic):
    address = validate('Contact', '', address)['email']
    return ('mailto:' + quote(address, safe='@') + '?subject=' + quote(SUBJECT)
            + '&body=' + quote(request_text(topic)))


def contact_path():
    return Path(os.getenv('LOCALAPPDATA') or Path.home()) / 'SafePCCompanion' / 'contact.json'


def read_contact():
    try:
        data = json.loads(contact_path().read_text(encoding='utf-8'))
    except FileNotFoundError:
        return None
    if not isinstance(data, dict) or set(data) != {'name', 'phone', 'email'}:
        raise ValueError('Invalid contact file.')
    return validate(**data)


def save_contact(contact):
    path = contact_path()
    if contact is None:
        path.unlink(missing_ok=True)
        return
    data = json.dumps(validate(**contact))
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode='w') as tmp:
        temp = Path(tmp.name)
        tmp.write(data)
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)

