from typing import Callable, TypeVar
import subprocess
import tempfile

T = TypeVar("T")

# obj, size -> file type, file content
Handler = Callable[[T, int], tuple[str, bytes]]
HandlerDict = dict[T, Handler[T]]


def string_handler(string: str, n_lines: int, suffix="txt"):
    return suffix, "\n".join(string.splitlines()[:n_lines]).encode()


HANDLERS: HandlerDict = {
    str: string_handler,
}


try:
    import numpy as np
    import matplotlib.pyplot as plt

    import io

    def numpy_handler(arr: np.ndarray, n_points: int):
        buf = io.BytesIO()

        fig, ax = plt.subplots()
        ax.plot(arr)
        fig.savefig(buf, format="pdf")
        plt.close(fig)

        return "pdf", buf.getvalue()

    HANDLERS |= {np.ndarray: numpy_handler}
except ImportError:
    pass


try:
    import polars as pl

    HANDLERS |= {
        pl.DataFrame: lambda df, n_rows: (
            "csv",
            df.head(n_rows).write_csv().encode(),
        )
    }
except ImportError:
    pass


try:
    import pandas as pd

    HANDLERS |= {
        pd.DataFrame: lambda df, n_rows: (
            "csv",
            df.head(n_rows).to_csv().encode(),
        )
    }
except ImportError:
    pass


# TODO: images?
# probably with PIL

# TODO: numpy?
# maybe plot 1d arrays as series like `plot(x)` in R?

# TODO: plot support for matplotlib/plotnine?
# maybe not necessary because those already have built-in graphics devices


def ql(
    obj: T,
    file_type: str | None = None,
    *,
    handler: Handler[T] | None = None,
    size=200,
    blocking=True,
) -> None:
    """
    Preview an object with macOS's quicklook utility.

    This is intended for interactive use, so we make no guarantees about
    the stability of features or the function signature.
    """

    suffix: str
    content: bytes

    if file_type:
        # if file type is passed, use it
        suffix = file_type
        content = (
            # use the provided handler if it exists
            handler(obj, size)
            if handler
            # cast string to bytes if it doesn't
            else string_handler(obj, size)[1]
            if isinstance(obj, str)
            # otherwise cast to bytes (may error)
            else bytes(obj)  # type: ignore
        )

    else:
        # otherwise search for a handler
        for t, handler in HANDLERS.items():
            if isinstance(obj, t):
                suffix, content = handler(obj, size)
                break
        else:
            raise TypeError(f"unable to display object of type {type(obj)}")

    # now display the bytes
    with tempfile.NamedTemporaryFile(suffix="." + suffix) as t:
        t.write(content)
        t.flush()

        quicklook_process = subprocess.Popen(
            ["qlmanage", "-p", t.name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        if blocking:
            quicklook_process.wait()
