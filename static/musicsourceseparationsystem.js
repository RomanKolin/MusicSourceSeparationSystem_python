const dnd = document.getElementById("div1_dnd");
const download = document.getElementById("p2_download");

//предотвращение открытия файла в браузере
['dragover', 'dragleave', 'drop'].forEach(e =>
{
    window.addEventListener(e, e2 =>
    {
        e2.preventDefault();
        e2.stopPropagation();
    });
});
//поведение dnd-зоны при взаимодействии с файлом
dnd.addEventListener('dragover', e =>
{
    e.preventDefault();
    dnd.classList.add('hover');
});
dnd.addEventListener('dragleave', e => dnd.classList.remove('hover'));
dnd.addEventListener('drop', e =>
{
    //предотвращение загрузки нескольких файлов, директорий
    if (e.dataTransfer.files.length > 1)
    {
        download.innerHTML = "You can process only one file at a time";
        return;
    }
    if (e.dataTransfer.items[0].webkitGetAsEntry().isDirectory)
    {
        download.innerHTML = "Wrong format";
        return;
    }

    //получение файла и его расширения и добавление их в интерфейс formdata для передачи данных на сервер
    const fil = e.dataTransfer.files[0];
    const ext = fil.name.split('.')[fil.name.split('.').length-1]
    const formdat = new FormData;
    formdat.append('file', fil)
    formdat.append('extension', ext)

    //сообщение пользователю о начале разделения аудиофайла на стемы
    download.innerHTML = "...";
    //POST для разделения аудиофайла на стемы
    fetch('/separate',
        {method: 'POST',
             body: formdat
        }).then(resp =>
        {
            //проверка формата файла
            if (!resp.ok)
                return resp.json().then(err =>
                {
                    throw new Error(err.error);
                });

            return resp.blob();
        }).then(blob =>
        {
            //создание ссылки для загрузки архива со стемами и их спектрограммами
            const link = document.createElement('a');
            link.href = window.URL.createObjectURL(blob);
            link.download = 'stems.zip';
            link.textContent = "Download"
            download.innerHTML = "";
            download.append(link);
        }).catch(err => download.innerHTML = err.message)

    e.preventDefault();
    dnd.classList.remove('hover');
});