import unittest

from wireviz_cable_generator.builder import CableBuilder, normalize_wireviz_color
from wireviz_cable_generator.connector_library import ConnectorLibrary
from wireviz_cable_generator.models import ConnectorDefinition, WireConnectionRow


def row(**overrides):
    data = dict(
        connection_id=1,
        source_row_num=10,
        source_device_ref="J1",
        source_terminal="1",
        function_text="TX",
        signal_type="data",
        cable_label="C-1",
        cable_spec="24/3 S",
        cable_part_number="PN-CABLE",
        wire_label=None,
        conductor_description=None,
        wire_part_number=None,
        wire_color="RED",
        awg=24,
        endpoint_text="J2:2",
        endpoint_device_ref="J2",
        endpoint_terminal="2",
        is_field_connection=False,
        is_no_connection=False,
        review_status="Imported - Needs Review",
    )
    data.update(overrides)
    return WireConnectionRow(**data)


class CableBuilderTests(unittest.TestCase):
    def test_builder_creates_conductor_and_preserves_source_row(self):
        library = ConnectorLibrary({"J1": ConnectorDefinition("J1"), "J2": ConnectorDefinition("J2")})
        cable, messages = CableBuilder(library).build("C-1", [row()])

        self.assertEqual(len(cable.conductors), 1)
        self.assertEqual(cable.conductors[0].source_row_num, 10)
        self.assertEqual(cable.conductors[0].color, "RD")
        self.assertFalse([message for message in messages if message.severity == "error"])

    def test_builder_warns_unknown_connectors_and_skips_no_connect(self):
        cable, messages = CableBuilder().build("C-1", [row(is_no_connection=True)])

        self.assertEqual(len(cable.conductors), 0)
        self.assertTrue(any(message.code == "no-connect-row" for message in messages))
        self.assertTrue(any(message.code == "empty-cable" for message in messages))


    def test_builder_warns_when_cable_label_spans_multiple_device_refs(self):
        library = ConnectorLibrary({
            "J1": ConnectorDefinition("J1"),
            "J2": ConnectorDefinition("J2"),
            "J3": ConnectorDefinition("J3"),
        })
        rows = [row(), row(source_device_ref="J1", endpoint_device_ref="J3", endpoint_terminal="3")]
        cable, messages = CableBuilder(library).build("C-1", rows)

        self.assertEqual(len(cable.conductors), 2)
        self.assertTrue(any(message.code == "multi-endpoint-cable" for message in messages))

    def test_color_normalization(self):
        self.assertEqual(normalize_wireviz_color("WHT"), "WH")
        self.assertEqual(normalize_wireviz_color("black"), "BK")


if __name__ == "__main__":
    unittest.main()
