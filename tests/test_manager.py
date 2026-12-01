from unittest.mock import Mock

from sagery.manager import Manager


class TestManager:
    def test_init(self) -> None:
        schema_operators = {Mock(): Mock()}
        queues = Mock()

        manager = Manager(schema_operators, queues)  # type: ignore[arg-type]
        assert manager.schema_operators == schema_operators
