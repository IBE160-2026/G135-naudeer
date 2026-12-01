"""Opt-in hosted demonstration, with its own database, images and secret."""
import os
from pathlib import Path
import re

from . import create_app


def create_public_demo(*, data_path=None, hostname=None):
    hostname = hostname or os.environ.get('TROLLADEL_PUBLIC_HOST', '')
    if not re.fullmatch(r'[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?', hostname) or '.' not in hostname:
        raise ValueError('Sett TROLLADEL_PUBLIC_HOST til den tildelte verten uten https:// eller sti.')
    # Never reuse the local demonstration's instance folder.
    folder = Path(data_path or os.environ.get('TROLLADEL_PUBLIC_DATA', '') or
                  Path(__file__).resolve().parents[1] / 'instance' / 'shared-demo').resolve()
    local_instance = Path(__file__).resolve().parents[1] / 'instance'
    if folder == local_instance.resolve():
        raise ValueError('Delt testdemo må ha en egen datamappe, ikke den lokale instance-mappen.')
    return create_app({'PUBLIC_DEMO': True, 'SESSION_COOKIE_SECURE': True,
                       'SESSION_COOKIE_NAME': 'trolladel_shared_demo',
                       'TRUSTED_HOSTS': [hostname]}, instance_path=str(folder))


if __name__ == '__main__':
    from .catalogue_demo import add_catalogue_examples
    from .demo_data import add_demo_data
    app = create_public_demo()
    with app.app_context():
        users, items = add_demo_data()
        extra, recategorized = add_catalogue_examples()
        print(f'Delt testdata klar: {users} nye fiktive personer, {items + extra} nye gjenstander, '
              f'{recategorized} sortert i nye kategorier.')
