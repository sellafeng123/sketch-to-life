"""Portable runtime discovery. No app paths, credentials, or network requests."""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys


def resolve_ffmpeg(explicit=None):
    requested = explicit or os.environ.get('FFMPEG_BINARY')
    if requested:
        candidate = shutil.which(str(requested)) or str(Path(requested).expanduser())
        if Path(candidate).is_file() and os.access(candidate, os.X_OK):
            return str(Path(candidate).resolve())
        raise RuntimeError('Specified FFmpeg is not executable: use an executable path, not a command with flags.')
    candidate = shutil.which('ffmpeg')
    if candidate:
        return str(Path(candidate).resolve())
    try:
        import imageio_ffmpeg
        candidate = imageio_ffmpeg.get_ffmpeg_exe()
        if Path(candidate).is_file() and os.access(candidate, os.X_OK):
            return str(Path(candidate).resolve())
    except (ImportError, RuntimeError, OSError):
        pass
    raise RuntimeError('FFmpeg missing. Install requirements.txt in a project virtual environment, '
                       'or pass --ffmpeg /path/to/ffmpeg (Windows: ffmpeg.exe).')


def diagnose(ffmpeg=None):
    checks = {'python': {'ok': sys.version_info >= (3, 9), 'version': sys.version.split()[0]},
              'pillow': {'ok': False}, 'ffmpeg': {'ok': False}}
    try:
        from PIL import Image, __version__
        checks['pillow'] = {'ok': hasattr(Image, 'Resampling'), 'version': __version__}
    except ImportError:
        pass
    try:
        binary = resolve_ffmpeg(ffmpeg)
        result = subprocess.run([binary, '-hide_banner', '-version'], capture_output=True, text=True, timeout=10)
        checks['ffmpeg'] = {'ok': result.returncode == 0, 'path': binary,
                            'version': result.stdout.splitlines()[0] if result.stdout else 'unknown'}
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        checks['ffmpeg']['error'] = str(exc)
    return {'ok': all(c['ok'] for c in checks.values()), 'checks': checks,
            'imageEditing': 'Must be verified through the host agent; this check makes no image/model requests.',
            'installHint': 'python -m venv .venv; use the venv Python to run -m pip install -r requirements.txt'}
