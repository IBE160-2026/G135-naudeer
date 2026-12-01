"""Create a source-only upload; never include databases, uploads or secrets."""
from pathlib import Path
import zipfile


def package(destination):
    root = Path(__file__).resolve().parents[1]
    files = [root / 'deploy' / name for name in ('wsgi.py', 'requirements.txt', 'HOSTING.md')]
    for folder in ('trolladel',):
        files.extend(path for path in (root / folder).rglob('*')
                     if path.is_file() and '__pycache__' not in path.parts
                     and (path.suffix in {'.py', '.sql', '.html', '.css', '.js', '.png', '.txt', '.ttf'}
                          or path.name == 'LICENSE'))
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation prevents overwriting a previously reviewed upload.
    with zipfile.ZipFile(destination, 'x', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, path.relative_to(root).as_posix())
    return destination


if __name__ == '__main__':
    print(package(Path(__file__).resolve().parents[1] / 'instance' / 'TrollaDel-hosting-20261011.zip'))
