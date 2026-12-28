import os
from pathlib import Path as StdPath

import pytest

from path import Path


@pytest.mark.parametrize('other_type', [str, Path, StdPath])
@pytest.mark.parametrize(
    ('value', 'other', 'expected'),
    [
        ('data/file', 'data', True),
        ('data', 'data', True),
        ('database/file', 'data', False),
        ('data', 'data/file', False),
        ('data/../file', 'data', True),
        ('data/./file', 'data', True),
        ('data/file', '.', True),
        ('.', 'data', False),
        ('../data', '..', True),
        ('data/file', '../data', False),
        ('DATA/file', 'data', os.name == 'nt'),
    ],
)
def test_is_relative_to(value, other, expected, other_type):
    assert Path(value).is_relative_to(other_type(other)) is expected


def test_is_relative_to_absolute_path(tmp_path):
    child = Path(tmp_path) / 'missing' / 'file'
    assert child.is_relative_to(tmp_path)
    assert not child.is_relative_to('missing')
    assert not Path('missing/file').is_relative_to(tmp_path)


def test_is_relative_to_invalid_type():
    with pytest.raises(TypeError):
        Path('data/file').is_relative_to(None)
