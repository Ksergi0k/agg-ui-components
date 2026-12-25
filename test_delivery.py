"""Check both exported components before delivery. Run with python -m unittest."""
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent


class ComponentDeliveryTests(unittest.TestCase):
    def check_export(self, filename, variables):
        path = ROOT / filename
        entries = ET.parse(path).findall('./properties/properties/entry')

        def records(key):
            tables = [e for e in entries if e.findtext('string') == key]
            self.assertEqual(len(tables), 1, key)
            return tables[0].findall('table/records/record')

        def field(row, name):
            values = row.findall(f"value[@name='{name}']")
            self.assertEqual(len(values), 1, name)
            return (values[0].text or '').strip()

        info = records('childInfo')
        self.assertEqual(len(info), 1)
        self.assertEqual(field(info[0], 'name'), path.parent.name)
        self.assertTrue(field(info[0], 'source'), 'Missing component source')
        names = [field(row, 'name') for row in records('componentVariables')]
        self.assertEqual(len(set(names)), len(names), 'Duplicate variable')
        self.assertFalse(variables.difference(names), variables.difference(names))
        dependencies = records('componentDependencies')
        modules = {field(row, 'name'): field(row, 'link') for row in dependencies}
        self.assertEqual(len(modules), len(dependencies), 'Duplicate module')
        self.assertEqual(modules['platform-ts-sdk'], '/web/static/js/ts-api.js')
        self.assertEqual(modules['utils'], '/web/static/js/sdk-component.js')

    def test_date_time_picker(self):
        self.check_export('advancedDateTimePicker/advancedDateTimePicker.prs', {
            'online', 'playing', 'presets', 'selectedPreset', 'range', 'maxPeriodDays',
        })

    def test_session_table(self):
        self.check_export('sessionTable/ui_component_sessionTable.prs', {'table', 'storageKey'})
