"""Relocate downloaded development .pc files without altering the host."""
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]/'native/octave/usr'
for p in (BASE/'lib/x86_64-linux-gnu/pkgconfig').glob('*.pc'):
    p.write_text(p.read_text().replace('=/usr',f'={BASE}'))
for p in (BASE/'lib/x86_64-linux-gnu').glob('*.so'):
    if p.is_symlink() and not p.exists():
        target=Path('/usr/lib/x86_64-linux-gnu')/p.readlink().name
        if target.exists():
            p.unlink();p.symlink_to(target)
