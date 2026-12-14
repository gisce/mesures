# -*- coding: utf-8 -*-
import bz2
import os
import tempfile

import pandas as pd
from mamba import description, it
from pandas.testing import assert_frame_equal

from mesures.utils import check_line_terminator_param, to_csv_compat


def assert_csv(frame, expected, **kwargs):
    original = frame.copy(deep=True)
    fd, path = tempfile.mkstemp()
    os.close(fd)
    try:
        to_csv_compat(frame, path, **kwargs)
        with open(path, 'rb') as handle:
            assert handle.read() == expected
    finally:
        os.unlink(path)
    assert_frame_equal(frame, original)


with description('to_csv_compat'):
    with it('preserves selected columns, encoded headers, decimals and CRLF in bzip2'):
        frame = pd.DataFrame({'value': [1.5], 'label': [u'Revisión;€'],
                              '__terminator__': ['existing']})
        columns = ['label', 'value']
        expected = u'label;value;__terminator___\r\n"Revisión;€";1,50;\r\n'
        assert_csv(
            frame, bz2.compress(expected.encode('iso-8859-15')),
            columns=columns, sep=';', decimal=',', float_format='%.2f',
            index=False, encoding='iso-8859-15', compression='bz2',
            **{check_line_terminator_param(): ';\r\n'}
        )
        assert columns == ['label', 'value']

    with it('preserves LF, index and an empty uncompressed frame'):
        frame = pd.DataFrame({'value': [42]}, index=pd.Index(['id'], name='key'))
        kwargs = {'sep': ';', check_line_terminator_param(): ';\n'}
        assert_csv(frame, b'key;value;__terminator__\nid;42;\n', **kwargs)
        assert_csv(frame.iloc[:0], b'key;value;__terminator__\n', **kwargs)
        assert_csv(frame.iloc[:0], b'', header=False, **kwargs)
