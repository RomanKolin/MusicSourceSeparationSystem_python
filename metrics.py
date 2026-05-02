import numpy
import torch
import musdb
from demucs.pretrained import get_model
from demucs.apply import apply_model

if torch.cuda.is_available():
    proc = 'cuda'
else:
    proc = 'cpu'

mod = get_model(name='htdemucs')
mod.to(proc)
mod.eval()

#инициализация датасета для дальнейшей сравнительной характеристики
dataset = musdb.DB(root="~/Downloads/musdb18hq", subsets="test", is_wav=True)
stems = ["drums", "bass", "other", "vocals"]
res = []

#расчет метрик SDR, SIR, SAR по формулам
def metrics(stem_dem, stem_mdb):
    scale = numpy.sum(stem_mdb * stem_dem, axis=-1, keepdims=True) / (numpy.sum(stem_mdb**2, axis=-1, keepdims=True))
    projection = scale * stem_mdb
    interference = stem_mdb - projection
    artifacts = stem_dem - projection

    #расчет соотношения звукового сигнала к различным типам искажений
    sdr = 10 * numpy.log10(numpy.sum(stem_mdb**2, axis=-1)/(numpy.sum((stem_mdb - stem_dem)**2, axis=-1)))
    #расчет соотношения звукового сигнала к помехам от других источников
    sir = 10 * numpy.log10(numpy.sum(stem_mdb**2, axis=-1) / (numpy.sum(interference**2, axis=-1)))
    #расчет соотношения звукового сигнала к артефактам
    sar = 10 * numpy.log10((numpy.sum(projection**2, axis=-1) + numpy.sum(interference**2, axis=-1))/(numpy.sum(artifacts ** 2, axis=-1)))

    return sdr, sir, sar

#сравнение стемов Demucs со стемами из musdb (разделенных при помощи модели Demucs сигналов с настоящими изолированными сигналами)
print("Stem metrics\n")
for i, aud in enumerate(dataset.tracks):
    print(f"{i+1}. {aud.name}")
    with torch.no_grad():
        sourc = apply_model(mod, torch.tensor(aud.audio.T, dtype=torch.float32).unsqueeze(0).to(proc))
    stem_demucs = sourc[0].cpu().numpy()
    stem_musdb = numpy.stack(
        [
        aud.targets["drums"].audio.T,
        aud.targets["bass"].audio.T,
        aud.targets["other"].audio.T,
        aud.targets["vocals"].audio.T
        ])
    min_len = min(stem_musdb.shape[-1], stem_demucs.shape[-1])
    stem_musdb = stem_musdb[..., :min_len]
    stem_musdb = stem_musdb.astype(numpy.float32)
    stem_demucs = stem_demucs[..., :min_len]
    stem_demucs = stem_demucs.astype(numpy.float32)
    dat_res = {}
    for j, st in enumerate(stems):
        sdr_metr, sir_metr, sar_metr = metrics(stem_demucs[j], stem_musdb[j])
        dat_res[st] = {
            "SDR": float(numpy.mean(sdr_metr)),
            "SIR": float(numpy.mean(sir_metr)),
            "SAR": float(numpy.mean(sar_metr))
        }
        print(f"{st}: "
              f"SDR={dat_res[st]['SDR']:.2f}, "
              f"SIR={dat_res[st]['SIR']:.2f}, "
              f"SAR={dat_res[st]['SAR']:.2f}")
    res.append(dat_res)

#расчет средних метрик датасета на основании метрик каждого аудиофайла
print("\nAverage stem metrics")
for name in stems:
    sdr_metr = [r[name]["SDR"] for r in res]
    sir_metr = [r[name]["SIR"] for r in res]
    sar_metr = [r[name]["SAR"] for r in res]
    print(f"{name}: "
          f"SDR={numpy.mean(sdr_metr):.2f}, "
          f"SIR={numpy.mean(sir_metr):.2f}, "
          f"SAR={numpy.mean(sar_metr):.2f}")