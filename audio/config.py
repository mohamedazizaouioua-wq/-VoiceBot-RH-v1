"""
Audio configuration pour PyAudio
"""

import pyaudio


def get_audio_format():
    """Retourne le format PyAudio (paInt16)"""
    return pyaudio.paInt16


def get_pyaudio_device_info():
    """Affiche info des devices audio disponibles"""
    p = pyaudio.PyAudio()
    print("=== Devices Audio Disponibles ===")
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        print(f"Device {i}: {info['name']}")
        print(f"  Channels: {info['maxInputChannels']} in, {info['maxOutputChannels']} out")
        print(f"  Sample rate: {info['defaultSampleRate']}")
    p.terminate()
