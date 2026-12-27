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

    def test_existing_components_are_delivered_only_to_new_listener(self) -> None:
        existing, later = object(), object()
        first: list[object] = list()
        second: list[tuple[object, set[str]]] = list()
        with Registry.listen_component_registered_event(lambda component, types: first.append(component)):
            Registry.register_component(existing, {"one", "two"})
            self.addCleanup(Registry.unregister_component, existing)
            with Registry.listen_component_registered_event(
                    lambda component, types: second.append((component, types)), existing_component_type="one"):
                self.assertEqual([existing], first)
                self.assertEqual([(existing, {"one"})], second)
                Registry.register_component(later, {"two"})
                self.addCleanup(Registry.unregister_component, later)
                self.assertEqual([existing, later], first)
                self.assertEqual([(existing, {"one"}), (later, {"two"})], second)


if __name__ == '__main__':
    logging.getLogger().setLevel(logging.DEBUG)
    unittest.main()
