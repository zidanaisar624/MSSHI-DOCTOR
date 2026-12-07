import unittest
from msshi_doctor_app.readiness import readiness_rows


class ReadinessTests(unittest.TestCase):
    def test_numeric_legacy_and_newer(self):
        for version in ('3.2.2','v3.1.9'):
            rows=readiness_rows({'installed_version':version})
            self.assertTrue(all(msg=='Core lama, cek dasar tersedia' for _,_,msg in rows))
        data={'installed_version':'3.2.10','target_root':'test','estimate_status':{'ready':True},'optional_probe_exit_codes':{'origin_status':1}}
        rows=readiness_rows(data)
        self.assertEqual([level for _,level,_ in rows],['INFO','OK','WARN'])
        self.assertTrue(all(len(f'[{level}] {name} | {msg}')<=55 for name,level,msg in rows))

    def test_passive_voice_never_claims_playback(self):
        data={'voice_doctor':{'components':{'1_microphone':{'windows_wavein_endpoints':1},'4_tts_playback':{'synthesis_verified':True}}}}
        self.assertEqual(readiness_rows(data)[0][1],'INFO')

    def test_self_check_needs_only_bundled_assets(self):
        from msshi_doctor_app.cli import run_cli
        self.assertEqual(run_cli(["--self-check"]),0)
