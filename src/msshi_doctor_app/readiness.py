"""Pure formatting of existing passive probes, shared by CLI and Tk."""
import re


def readiness_rows(report):
    match = re.match(r'^v?(\d+)\.(\d+)\.(\d+)', str(report.get('installed_version') or ''))
    old = match and tuple(map(int, match.groups())) <= (3, 2, 2)
    rows = []
    for name, key, ready, failed in (
        ('MSSHIVoice','voice_doctor','Jalur suara siap di sesi ini','Transkripsi lokal gagal'),
        ('Estimator $1.00','estimate_status','Pratinjau biaya lokal siap','Pratinjau biaya gagal'),
        ('Path to Origin','origin_status','Pemeriksaan brief lokal siap','Pemeriksaan brief gagal'),
    ):
        data = report.get(key) or {}
        code = (report.get('optional_probe_exit_codes') or {}).get(key)
        level = 'INFO'
        if old:
            msg = 'Core lama, cek dasar tersedia'
        elif code not in (None, 0):
            level, msg = 'WARN', failed
        elif not data and not report.get('target_root'):
            level, msg = 'WARN', 'Core belum merespons'
        elif not data and not match:
            msg = 'Versi Core belum diketahui'
        elif key == 'voice_doctor' and isinstance(data.get('components'),dict):
            comp = data['components']
            mic = comp.get('1_microphone') or {}
            stt = comp.get('2_stt') or {}
            bind = comp.get('3_session_binding') or {}
            tts = comp.get('4_tts_playback') or {}
            if mic.get('windows_wavein_endpoints') == 0:
                level, msg = 'WARN', 'Mikrofon tidak tersedia'
            elif stt.get('status') == 'OPTIONAL_NOT_INSTALLED':
                msg = 'Transkripsi lokal belum diaktifkan'
            elif bind.get('status') == 'DISCONNECTED':
                level, msg = 'WARN', 'Sesi suara terputus'
            elif tts.get('status') in ('FAILED','ERROR'):
                level, msg = 'WARN', 'OmniVoice belum bisa memutar suara'
            elif all((mic.get('capture_verified'),stt.get('transcription_verified'),bind.get('session_verified'),tts.get('playback_verified'))):
                level, msg = 'OK', ready
            else:
                msg = 'Komponen ada, suara belum diuji'
        elif data.get('ready') is True:
            level, msg = 'OK', ready
        else:
            msg = 'Periksa status saat Core siap'
        rows.append((name, level, msg))
    return rows


def component_details(report):
    voice = (report.get('voice_doctor') or {}).get('components') or {}
    labels = (
        ('Mikrofon','1_microphone',{'HARDWARE_DETECTED_NOT_LIVE_TESTED':'Terdeteksi, belum direkam','NOT_LIVE_TESTED_PASSIVE_CHECK':'Belum diuji'}),
        ('Transkripsi lokal','2_stt',{'READY_LOCAL_DEPS':'Runtime terpasang','OPTIONAL_NOT_INSTALLED':'Belum diaktifkan'}),
        ('Sesi Hermes','3_session_binding',{'PROVEN_ROLE_ROUTING_AND_TERMINAL_PILOT':'Pilot sesi tersedia','DISCONNECTED':'Terputus'}),
        ('Suara OmniVoice','4_tts_playback',{'VERIFIED_LOCAL_CPU':'Sintesis lokal terverifikasi','PENDING_RUNTIME_INSTALL':'Runtime belum siap'}),
    )
    rows = []
    for title,key,descriptions in labels:
        part = voice.get(key) or {}
        detail = descriptions.get(part.get('status'),'Belum diketahui')
        if key == '4_tts_playback' and part.get('synthesis_verified') is True:
            detail = 'Sintesis lokal terverifikasi'
        rows.append(f'{title} · {detail}')
    return rows
