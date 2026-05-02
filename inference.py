import os
import numpy
import matplotlib.pyplot as mplpl
import torch
import librosa
import soundfile
import hashlib
from pydub import AudioSegment
from demucs.pretrained import get_model
from demucs.apply import apply_model

#проверка возможности использования GPU для более быстрого разделения аудиофайла на стемы
if torch.cuda.is_available():
    proc = 'cuda'
else:
    proc = 'cpu'

#выбор одной из моделей Demucs для разделения аудиофайла на стемы
mod = get_model(name='htdemucs')
mod.to(proc)
mod.eval()

#загрузка аудиофайла и возвращение массива аудиосэмплов
def loading(path, sr= 44100):
    audio, sr = librosa.load(path, sr=sr, mono=False)
    if audio.ndim == 1:
        audio = numpy.expand_dims(audio, axis=0)

    return torch.tensor(audio)

#разделение аудиофайла на стемы
def separation(tens):
    with torch.no_grad():
        sourc = apply_model(mod, tens.unsqueeze(0).to(proc))

    return sourc[0].cpu()

#сохранение стемов либо в формате .mp3, либо .wav (в зависимости от формата исходного аудиофайла)
def saving(sourc, sr, stems, ext):
    stem = ['drums', 'bass', 'other', 'vocals']
    os.makedirs(stems, exist_ok=True)
    #определение тишины (ниже 30 дБ) на концах аудиофайла путем преобразования стерео канала в моно на вспомогательном аудиофайле
    audtrim = sourc.sum(dim=0).T.numpy()
    audtrim_mon = audtrim.mean(axis=1)
    audtrim, idx = librosa.effects.trim(audtrim_mon, top_db=30)
    start_idx = idx[0]
    end_idx = idx[1]
    for i, st in enumerate(stem):
        aud = sourc[i].T.numpy()
        #удаление тишины на концах аудиофайла на основе вспомогательного аудиофайла
        aud = aud[start_idx:end_idx]
        #запись стема в формате исходного аудиофайла с использованием библиотеки pydub для .mp3 и soundfile для .wav
        if ext == "mp3":
            audseg = AudioSegment((aud*32767).astype(numpy.int16).tobytes(), frame_rate=sr, sample_width=2, channels=2)
            audseg.export(os.path.join(stems, f"{st}.mp3"), format="mp3", bitrate='320k')
        elif ext == "wav":
            soundfile.write(os.path.join(stems, f"{st}.wav"), aud, sr)
        #создание спектрограммы стема
        spectrogram(aud, sr, st, os.path.join(stems, f"{st}.png"))

#хэширование аудиофайла алгоритмом md5
def hashing(path):
    with open(path, "rb") as fil:
        return hashlib.md5(fil.read()).hexdigest()

#кэширование аудиофайла по его хэшу для более быстрой обработки этого файла в будущем
def caching(path, ext):
    cache = "cache"
    os.makedirs(cache, exist_ok=True)
    fil = hashing(path)
    stems = os.path.join(cache, fil, ext)
    if os.path.exists(stems):
        return stems
    audio = loading(path)
    sourc = separation(audio)
    saving(sourc, 44100, stems, ext)

    return stems

#создание спектрограмм для стемов
def spectrogram(aud, sr, st, path):
    aud = aud.mean(axis=1)
    #использование метода кратковременного преобразования Фурье для спектрограммы
    db = librosa.amplitude_to_db(numpy.abs(librosa.stft(aud)), ref=numpy.max)
    mplpl.figure(figsize=(7, 3))
    #визуализация спектрограммы с помощью библиотек librosa и matplotlib
    librosa.display.specshow(db, sr=sr, x_axis='time', y_axis='log')
    mplpl.title(st.capitalize())
    mplpl.colorbar(format="%.0f dB")
    mplpl.tight_layout()
    mplpl.savefig(path)
    mplpl.close()