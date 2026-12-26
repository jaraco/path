"""Filesystem predicates shared with pathlib."""

import os
import socket

import pytest

from path import Path


@pytest.mark.parametrize(
    'predicate', ['is_block_device', 'is_char_device', 'is_fifo', 'is_socket']
)
@pytest.mark.parametrize('kind', ['file', 'directory', 'missing'])
def test_ordinary_paths_are_not_special(tmp_path, predicate, kind):
    target = tmp_path / kind
    if kind == 'file':
        target.write_text('content', encoding='utf-8')
    elif kind == 'directory':
        target.mkdir()
    assert not getattr(Path(target), predicate)()


def test_mount_predicate():
    assert Path(os.path.abspath(os.sep)).is_mount()


def test_symlink_predicate_on_regular_file(tmp_path):
    target = tmp_path / 'regular'
    target.touch()
    assert not Path(target).is_symlink()


@pytest.mark.skipif(os.name != 'posix', reason='requires POSIX special files')
def test_fifo_predicate(tmp_path):
    target = tmp_path / 'pipe'
    os.mkfifo(target)
    assert Path(target).is_fifo()
    assert not Path(target).is_socket()


@pytest.mark.skipif(os.name != 'posix', reason='requires a filesystem Unix socket')
def test_socket_predicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
        listener.bind('local.sock')
        assert Path('local.sock').is_socket()
        assert not Path('local.sock').is_fifo()


@pytest.mark.skipif(
    os.name != 'posix', reason='requires POSIX device and symlink support'
)
def test_character_device_and_symlink(tmp_path):
    if not os.path.exists('/dev/null'):
        pytest.skip('/dev/null is not available')
    assert Path('/dev/null').is_char_device()
    link = tmp_path / 'link'
    link.symlink_to('/dev/null')
    assert Path(link).is_symlink()
    assert Path(link).is_char_device()
