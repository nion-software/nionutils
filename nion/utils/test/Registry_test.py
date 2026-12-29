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

    def test_existing_components_go_only_to_the_new_listener(self) -> None:
        calls: list[tuple[str, object, set[str]]] = list()
        first = Registry.listen_component_registered_event(lambda c, types: calls.append(("first", c, types)))
        existing, other = object(), object()
        Registry.register_component(existing, {"one", "two"})
        self.addCleanup(Registry.unregister_component, existing)
        Registry.register_component(other, {"two"})
        self.addCleanup(Registry.unregister_component, other)
        calls.clear()

        second = Registry.listen_component_registered_event(
            lambda c, types: calls.append(("second", c, types)), replay_existing="one")
        self.assertEqual([("second", existing, {"one"})], calls)

        # The replay type does not filter subsequent registrations.
        calls.clear()
        later = object()
        Registry.register_component(later, {"three"})
        self.addCleanup(Registry.unregister_component, later)
        self.assertEqual([("first", later, {"three"}), ("second", later, {"three"})], calls)

    def test_replay_is_opt_in_and_explicit_broadcast_still_reaches_all_listeners(self) -> None:
        existing = object()
        Registry.register_component(existing, {"one"})
        self.addCleanup(Registry.unregister_component, existing)
        calls: list[str] = list()
        first = Registry.listen_component_registered_event(lambda c, types: calls.append("first"))
        second = Registry.listen_component_registered_event(lambda c, types: calls.append("second"))
        self.assertEqual([], calls)
        Registry.fire_existing_component_registered_events("one")
        self.assertEqual(["first", "second"], calls)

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


if __name__ == '__main__':
    logging.getLogger().setLevel(logging.DEBUG)
    unittest.main()
