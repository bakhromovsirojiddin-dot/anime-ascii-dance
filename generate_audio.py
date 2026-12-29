import math
import struct
import wave
import random

def generate_chiptune_audio(filename="audio.wav", num_loops=4):
    """
    Генерирует зажигательный 8-битный chiptune танцевальный трек
    и сохраняет его в WAV формат, поддерживаемый pygame.mixer.
    """
    sample_rate = 44100
    bpm = 135
    beat_duration = 60.0 / bpm
    step_duration = beat_duration / 4.0  # 16-я нота

    # Частоты нот (Hz)
    NOTE_FREQS = {
        'C3': 130.81, 'E3': 164.81, 'G3': 196.00, 'A3': 220.00,
        'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23,
        'G4': 392.00, 'A4': 440.00, 'B4': 493.88,
        'C5': 523.25, 'D5': 587.33, 'E5': 659.25, 'F5': 698.46,
        'G5': 783.99, 'A5': 880.00, 'B5': 987.77,
        'REST': 0
    }

    # Мелодия (16 шагов на такт, всего 4 такта = 64 шага)
    melody_pattern = [
        # Такт 1
        'E5', 'REST', 'E5', 'G5', 'A5', 'REST', 'A5', 'REST',
        'G5', 'REST', 'E5', 'REST', 'D5', 'REST', 'E5', 'REST',
        # Такт 2
        'C5', 'REST', 'C5', 'D5', 'E5', 'REST', 'E5', 'REST',
        'D5', 'REST', 'C5', 'REST', 'D5', 'REST', 'G4', 'REST',
        # Такт 3
        'E5', 'REST', 'E5', 'G5', 'A5', 'REST', 'A5', 'REST',
        'G5', 'REST', 'E5', 'REST', 'D5', 'REST', 'E5', 'REST',
        # Такт 4
        'C5', 'REST', 'D5', 'REST', 'E5', 'REST', 'D5', 'REST',
        'C5', 'REST', 'C5', 'REST', 'C5', 'REST', 'REST', 'REST'
    ]

    bass_pattern = [
        'A3', 'A3', 'A3', 'A3', 'F3', 'F3', 'F3', 'F3',
        'C3', 'C3', 'C3', 'C3', 'G3', 'G3', 'G3', 'G3',
        'A3', 'A3', 'A3', 'A3', 'F3', 'F3', 'F3', 'F3',
        'C3', 'C3', 'G3', 'G3', 'A3', 'A3', 'A3', 'A3'
    ]

    total_steps = len(melody_pattern) * num_loops
    total_samples = int(total_steps * step_duration * sample_rate)

    samples = []
    
    # Генерация аудио
    lead_phase = 0.0
    bass_phase = 0.0

    step_samples = int(step_duration * sample_rate)

    for loop in range(num_loops):
        for step_idx, note_name in enumerate(melody_pattern):
            note_freq = NOTE_FREQS.get(note_name, 0)
            
            # Басовая нота (меняется каждые 2 шестнадцатых = 8-я нота)
            bass_step_idx = (step_idx // 2) % len(bass_pattern)
            bass_note_name = bass_pattern[bass_step_idx]
            bass_freq = NOTE_FREQS.get(bass_note_name, 0)

            # Ритмические паттерны
            is_kick = (step_idx % 4 == 0)      # Бочка на каждую четверть
            is_snare = (step_idx % 4 == 2)     # Снейр на слабые доли
            is_hihat = (step_idx % 2 == 1)     # Хэт на промежутки

            for s in range(step_samples):
                t_in_step = s / sample_rate

                # 1. Lead (Pulse / Square wave)
                lead_val = 0.0
                if note_freq > 0:
                    lead_phase += note_freq / sample_rate
                    # Square wave с 25% duty cycle для классического 8-битного звука
                    lead_val = 0.25 if (lead_phase % 1.0) < 0.25 else -0.25
                    # Огибающая затухания
                    envelope = max(0.0, 1.0 - (t_in_step / step_duration) * 0.8)
                    lead_val *= envelope

                # 2. Bass (Triangle wave)
                bass_val = 0.0
                if bass_freq > 0:
                    bass_phase += bass_freq / sample_rate
                    p = bass_phase % 1.0
                    bass_val = (4.0 * abs(p - 0.5) - 1.0) * 0.22

                # 3. Percussion (Noise & Thump)
                drum_val = 0.0
                if is_kick:
                    # Бочка: быстро падающий синус
                    decay = max(0.0, 1.0 - (t_in_step / 0.12))
                    kick_freq = 140.0 * decay + 40.0
                    drum_val += math.sin(2.0 * math.pi * kick_freq * t_in_step) * 0.4 * decay
                
                if is_snare:
                    # Снейр: белый шум с быстрым спадом
                    decay = max(0.0, 1.0 - (t_in_step / 0.14))
                    drum_val += (random.random() * 2.0 - 1.0) * 0.25 * decay

                if is_hihat:
                    # Хэт: короткий металлический шум
                    decay = max(0.0, 1.0 - (t_in_step / 0.05))
                    drum_val += (random.random() * 2.0 - 1.0) * 0.12 * decay

                # Суммирование и микширование
                mix = lead_val + bass_val + drum_val
                # Клиппинг
                mix = max(-0.95, min(0.95, mix))
                int_sample = int(mix * 32767)
                samples.append(int_sample)

    # Запись в WAV
    with wave.open(filename, 'w') as wf:
        wf.setnchannels(1)        # Моно
        wf.setsampwidth(2)        # 16 бит
        wf.setframerate(sample_rate)
        raw_bytes = struct.pack(f'<{len(samples)}h', *samples)
        wf.writeframes(raw_bytes)

    print(f"[OK] Сгенерирован демо-трек: {filename} (длительность: ~{len(samples)/sample_rate:.1f} сек.)")

if __name__ == "__main__":
    generate_chiptune_audio("audio.wav")
