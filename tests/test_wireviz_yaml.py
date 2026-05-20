import unittest

from wireviz_cable_generator.builder import CableBuilder
from wireviz_cable_generator.connector_library import ConnectorLibrary
from wireviz_cable_generator.models import ConnectorDefinition, WireConnectionRow
from wireviz_cable_generator.wireviz_yaml import cable_to_wireviz


class WireVizYamlTests(unittest.TestCase):
    def test_wireviz_yaml_shape(self):
        row = WireConnectionRow(
            connection_id=1,
            source_row_num=4,
            source_device_ref="J-DATA-32",
            source_terminal="1",
            function_text="TX",
            signal_type="data",
            cable_label="C-128",
            cable_spec="24/3 S",
            cable_part_number=None,
            wire_label=None,
            conductor_description=None,
            wire_part_number=None,
            wire_color="RED",
            awg=24,
            endpoint_text="DAQM-11:1-8",
            endpoint_device_ref="DAQM-11",
            endpoint_terminal="1-8",
            is_field_connection=False,
            is_no_connection=False,
            review_status="Imported - Needs Review",
        )
        library = ConnectorLibrary({
            "J-DATA-32": ConnectorDefinition("J-DATA-32", connector_type="RJ11", pinlabels={"1": "TX"}),
            "DAQM-11": ConnectorDefinition("DAQM-11", connector_type="DAQ", pinlabels={"1-8": "TX"}),
        })
        cable, messages = CableBuilder(library).build("C-128", [row])
        data = cable_to_wireviz(cable, library)

        self.assertEqual(data["metadata"]["title"], "C-128")
        self.assertEqual(data["cables"]["C-128"]["wirecount"], 1)
        self.assertEqual(data["cables"]["C-128"]["colors"], ["RD"])
        self.assertEqual(data["connections"][0][0], {"J-DATA-32": ["1"]})
        self.assertFalse([message for message in messages if message.severity == "error"])


if __name__ == "__main__":
    unittest.main()
