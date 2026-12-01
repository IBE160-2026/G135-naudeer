"""Use with the provider's WSGI hosting, not Flask's development server.

Set TROLLADEL_PUBLIC_HOST to the exact allocated hostname in the provider's
WSGI configuration before importing this file. Do not put credentials here.
"""
from trolladel.public_demo import create_public_demo

application = create_public_demo()
