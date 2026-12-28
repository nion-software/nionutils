# standard libraries
import logging
import unittest

# local libraries
from nion.utils import Registry


class TestConverter(unittest.TestCase):

    def setUp(self) -> None:
        pass

    def tearDown(self) -> None:
        pass

    def test_registering_same_component_with_different_types_succeeds(self) -> None:
        o = object()
        Registry.register_component(o, {"one", "two"})
        Registry.register_component(o, {"three"})
        self.assertEqual(o, Registry.get_component("one"))
        self.assertEqual(o, Registry.get_component("three"))
        Registry.unregister_component(o, {"three"})
        self.assertEqual(o, Registry.get_component("one"))
        self.assertIsNone(Registry.get_component("three"))
        Registry.unregister_component(o)
        self.assertIsNone(Registry.get_component("one"))

    def test_unregistering_component_without_types_reports_all_component_types(self) -> None:
        # regression test for https://github.com/nion-software/nionutils/issues/50
        o = object()
        unregistered: list[tuple[object, set[str]]] = list()
        Registry.register_component(o, {"one", "two"})

        def component_unregistered(component: object, component_types: set[str]) -> None:
            unregistered.append((component, set(component_types)))

        listener = Registry.listen_component_unregistered_event(component_unregistered)
        try:
            Registry.unregister_component(o)
            self.assertEqual([(o, {"one", "two"})], unregistered)
        finally:
            listener.close()


if __name__ == '__main__':
    logging.getLogger().setLevel(logging.DEBUG)
    unittest.main()
