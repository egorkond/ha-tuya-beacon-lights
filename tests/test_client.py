"""Run from the repository root with python -m unittest discover -s tests in HA."""
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from custom_components.tuya_beacon import config_flow, diagnostics, light


class ClientTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.api = AsyncMock()
        self.api.command.return_value = {"light": {"on": True}}
        coordinator = Mock(data={"target_mac": "private", "light": {
            "brightness": 100, "rgb_color": [1, 2, 3]}})
        self.entry = SimpleNamespace(
            data={"power_only": True, "api_token": "private"},
            title="Test", unique_id="test",
            runtime_data=SimpleNamespace(api=self.api, coordinator=coordinator))

    async def test_power_only(self):
        lamp = light.TuyaBeaconLight(self.entry)
        self.assertIsNone(lamp.brightness)
        self.assertIsNone(lamp.rgb_color)
        await lamp.async_turn_on(brightness=99, rgb_color=(10, 20, 30))
        self.api.command.assert_awaited_once_with({"state": "on"})
        await lamp.async_turn_off()
        self.api.command.assert_awaited_with({"state": "off"})

    async def test_legacy_rgb(self):
        del self.entry.data["power_only"]
        lamp = light.TuyaBeaconLight(self.entry)
        await lamp.async_turn_on(brightness=99, rgb_color=(10, 20, 30))
        self.api.command.assert_awaited_once_with(
            {"state": "on", "brightness": 99, "rgb_color": [10, 20, 30]})

    async def test_diagnostics(self):
        result = await diagnostics.async_get_config_entry_diagnostics(None, self.entry)
        self.assertEqual(result, {"power_only": True, "ready": False,
                                  "protocol_confirmed": False})
