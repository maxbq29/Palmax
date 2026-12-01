from .base import Base  # noqa: F401
from .com import *  # noqa: F401,F403
from .gen import *  # noqa: F401,F403
from .inv import *  # noqa: F401,F403
from .pto import *  # noqa: F401,F403
from .seg import *  # noqa: F401,F403

from . import com, gen, inv, pto, seg  # noqa: E402

MODELOS = {
    nombre: obj
    for mod in (seg, gen, pto, inv, com)
    for nombre, obj in vars(mod).items()
    if isinstance(obj, type) and issubclass(obj, Base) and obj is not Base and hasattr(obj, "__tablename__")
}
