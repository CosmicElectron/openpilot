from openpilot.common.test import OpenpilotTestCase
import openpilot.cereal.messaging as messaging

from opendbc.car.byd.values import CAR as BYD
from opendbc.car.toyota.values import CAR as TOYOTA
from openpilot.selfdrive.test.process_replay import replay_process_with_name


class TestDolphinRecord(OpenpilotTestCase):
  def test_forced_car_is_only_recorded(self):
    # this branch must never control a car: run the real card process with the car forced by name
    for fingerprint in (BYD.BYD_ATTO_3, TOYOTA.TOYOTA_COROLLA_TSS2):
      with self.subTest(fingerprint=fingerprint):
        msgs = []
        for _ in range(500):
          msgs.append(messaging.new_message("can", 1).as_reader())
          msgs.append(messaging.new_message("carState").as_reader())
          msgs.append(messaging.new_message("carParams").as_reader())
        out = replay_process_with_name("card", msgs, fingerprint=fingerprint)

        car_params = [m.carParams for m in out if m.which() == "carParams"]
        assert len(car_params) > 0
        for CP in car_params:
          assert CP.carFingerprint == "MOCK"
          assert CP.passive
          assert [str(cfg.safetyModel) for cfg in CP.safetyConfigs] == ["noOutput"]

        assert sum(len(m.sendcan) for m in out if m.which() == "sendcan") == 0
        assert any(m.which() == "carState" for m in out)
