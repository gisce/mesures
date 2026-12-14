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
