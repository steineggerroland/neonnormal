"""Upload a verified static build via SFTP without deleting unrelated server files."""
from __future__ import annotations
import os
from pathlib import Path, PurePosixPath
import stat
import tempfile
import uuid


def remote_root(value: str) -> str:
    """Require an absolute directory; / supports accounts confined to the website."""
    path = PurePosixPath(value)
    if not path.is_absolute() or '..' in path.parts or any(c in value for c in '\n\r\0'):
        raise ValueError('SFTP_TARGET must be an absolute directory without parent traversal.')
    return str(path)


def build_files(directory: Path) -> list[Path]:
    if not (directory / 'index.html').is_file():
        raise ValueError('Build has no index.html.')
    paths = sorted(directory.rglob('*'))
    if any(p.is_symlink() for p in paths):
        raise ValueError('Symlinks are not allowed in the build.')
    # Assets precede HTML so newly published pages never reference missing assets.
    return sorted((p for p in paths if p.is_file()), key=lambda p: (p.suffix == '.html', p.as_posix()))


def ensure_directory(sftp, path: str) -> None:
    try:
        info = sftp.lstat(path)
    except FileNotFoundError:
        parent = str(PurePosixPath(path).parent)
        if parent != path:
            ensure_directory(sftp, parent)
        sftp.mkdir(path)
        info = sftp.lstat(path)
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError('Remote target path must contain only directories, not symlinks.')


def upload(sftp, directory: Path, target: str) -> int:
    target = remote_root(target)
    paths = build_files(directory)
    # Validate every ancestor too; do not follow a configured remote symlink.
    current = ''
    for part in PurePosixPath(target).parts[1:]:
        current += '/' + part
        ensure_directory(sftp, current)
    for source in paths:
        destination = str(PurePosixPath(target) / source.relative_to(directory).as_posix())
        ensure_directory(sftp, str(PurePosixPath(destination).parent))
        temporary = destination + '.upload-' + uuid.uuid4().hex
        try:
            sftp.put(str(source), temporary, confirm=True)
            # Requires the OpenSSH POSIX rename extension; fail without deleting the old file.
            sftp.posix_rename(temporary, destination)
        finally:
            try:
                sftp.remove(temporary)
            except FileNotFoundError:
                pass
    return len(paths)


def main() -> None:
    import paramiko
    required = ['SFTP_HOST', 'SFTP_USER', 'SFTP_PASSWORD', 'SFTP_KNOWN_HOSTS', 'SFTP_TARGET']
    if any(not os.environ.get(key) for key in required):
        raise ValueError('Missing required SFTP configuration. See docs/deployment.md.')
    target = remote_root(os.environ['SFTP_TARGET'])
    directory = Path('dist')
    build_files(directory)
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8') as known_hosts:
        known_hosts.write(os.environ['SFTP_KNOWN_HOSTS'] + '\n')
        known_hosts.flush()
        with paramiko.SSHClient() as client:
            client.load_host_keys(known_hosts.name)
            client.set_missing_host_key_policy(paramiko.RejectPolicy())
            client.connect(os.environ['SFTP_HOST'], port=int(os.environ.get('SFTP_PORT', '22')),
                           username=os.environ['SFTP_USER'], password=os.environ['SFTP_PASSWORD'],
                           look_for_keys=False, allow_agent=False, timeout=30, auth_timeout=30,
                           banner_timeout=30)
            with client.open_sftp() as sftp:
                sftp.get_channel().settimeout(60)
                count = upload(sftp, directory, target)
                print(f'Deployed {count} files via SFTP.')


if __name__ == '__main__':
    main()
