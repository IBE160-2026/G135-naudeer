"""Isolated local QA preview. Never import real/local runtime records or secrets."""
import argparse
import tempfile
from pathlib import Path

from . import create_app
from .catalogue_demo import add_catalogue_examples
from .demo_data import add_demo_data
from .community_demo import seed_community_demo


def main():
    parser = argparse.ArgumentParser(description='Start a fresh fictional TrollaDel preview.')
    parser.add_argument('--port', type=int, default=5173)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1] / 'instance'
    root.mkdir(exist_ok=True)
    # New directory for every run: never reset an existing database or overwrite uploads.
    preview_dir = Path(tempfile.mkdtemp(prefix='marketplace-preview-', dir=root))
    app = create_app({'COMMUNITY_MODERATORS':(1,)}, instance_path=str(preview_dir))
    with app.app_context():
        add_demo_data()
        add_catalogue_examples()
        seed_community_demo()
    print(f'Isolated fictional preview: {preview_dir}', flush=True)
    app.run(host='127.0.0.1', port=args.port, debug=False, use_reloader=False)


if __name__ == '__main__':
    main()
