import inspect
import pandas as pd

def check_line_terminator_param():
    if hasattr(inspect, 'signature'):
        params = inspect.signature(pd.DataFrame.to_csv).parameters
    else:
        params = inspect.getargspec(pd.DataFrame.to_csv).args

    if 'line_terminator' in params:
        return 'line_terminator'
    return 'lineterminator'

def to_csv_compat(dataf, file_path, **kwargs):
    param = check_line_terminator_param()
    separator = kwargs.get('sep', ',')
    terminator = kwargs.get(param)

    if terminator in (separator + '\n', separator + '\r\n'):
        # Inserting a new column only changes the copied frame's structure.
        dataf = dataf.copy(deep=False)

        # Create an empty column to simulate the original line terminator
        column = '__terminator__'
        while column in dataf.columns:
            column += '_'

        dataf.insert(len(dataf.columns), column, '')

        # Include the additional column when an explicit selection is used
        if kwargs.get('columns') is not None:
            kwargs['columns'] = list(kwargs['columns']) + [column]

        kwargs[param] = terminator[len(separator):]

    return dataf.to_csv(file_path, **kwargs)


class _TimestampWindows(object):
    """Index repeated half-open text windows without changing output row order."""

    def __init__(self, frame, start, end):
        self.frame = frame
        self.timestamps = frame['timestamp']
        self.positions = None
        self.sorted_values = None
        if len(frame) < 10000:
            return
        text_range = (type(start) is str and type(end) is str
                      and str(self.timestamps.dtype) in ('object', 'string')
                      and start[:7] != end[:7]
                      and all(type(value) is str for value in self.timestamps))
        time_range = (str(self.timestamps.dtype).startswith('datetime64[')
                      and not self.timestamps.isna().any()
                      and (end.date() - start.date()).days >= 14)
        if text_range or time_range:
            self.positions = self.timestamps.argsort(kind='mergesort').values
            self.sorted_values = self.timestamps.iloc[self.positions]

    def slice(self, start, end):
        if self.positions is None:
            return self.frame[(self.timestamps >= start) & (self.timestamps < end)].copy()
        lo, hi = self.sorted_values.searchsorted([start, end], side='left')
        positions = self.positions[lo:hi].copy()
        positions.sort()
        return self.frame.iloc[positions].copy()
