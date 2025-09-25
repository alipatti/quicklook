from string import ascii_letters

import polars as pl
import pandas as pd
import numpy as np

from quicklook import ql


def test_string():
    ql("this is a string")


def test_md():
    ql("# A Heading\n\nthis should be **bold**\n\n - a\n - list", "md")


def test_html():
    ql("this should be <b>bold</b>", "html")


def test_polars():
    df = pl.DataFrame(
        {
            "floats": [0.1, 0.2, 0.3],
            "ints": [1, 2, 3],
            "strings": list(ascii_letters[:3]),
        }
    )

    ql(df)


def test_pandas():
    df = pd.DataFrame(
        {
            "floats": [0.1, 0.2, 0.3],
            "ints": [1, 2, 3],
            "strings": list(ascii_letters[:3]),
        }
    )

    ql(df)


def test_numpy():
    arr = np.sin(np.linspace(0, 10, 100))

    ql(arr)


def test_image():
    raise NotImplementedError
