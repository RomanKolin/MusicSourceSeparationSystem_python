import os
import tempfile
import zipfile
from flask import Flask, request, jsonify, render_template, send_file
from inference import caching

app = Flask(__name__)

@app.route('/')
def music_source_separation_system():
    return render_template('musicsourceseparationsystem.html')

@app.route('/separate', methods=['POST'])
def separation():
    fil = request.files['file']
    ext = request.form.get("extension")
    #проверка расширения аудиофайла
    if not str(fil.filename).lower().endswith(('.mp3', '.wav')):
        return jsonify({'error': 'Wrong format'}), 400

    #создание временной директории и архива для скачивания, куда запишутся стемы и их спектрограммы
    with tempfile.TemporaryDirectory() as tempdir:
        path = os.path.join(tempdir, str(fil.filename))
        fil.save(path)
        #вызов функции кэширования аудиофайла из модуля инференса
        stems = caching(path, ext)
        zipfil = os.path.join(tempdir, 'stems.zip')
        #добавление в архив стемов в формате исходного аудиофайла и их спектрограмм
        with zipfile.ZipFile(zipfil, 'w') as zf:
            for stem in[f'drums.{ext}', f'bass.{ext}', f'other.{ext}', f'vocals.{ext}']:
                zf.write(os.path.join(stems, stem), arcname=stem)
            for stem in[f'drums.png', f'bass.png', f'other.png', f'vocals.png']:
                zf.write(os.path.join(stems, stem), arcname=stem)
        return send_file(zipfil, as_attachment=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)