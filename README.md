# Music source separation system
This is music source separation system that splits audiotrack into stems such as vocals, bass, drums and other. The system uses Demucs deep learning model to process audiotracks

![Preview](images/stems.png)

## Functional
You should drag and drop your audiofile into processing area and wait until the download link appears, then download archive with stems and their spectrograms. You can upload only one .mp3/.wav file at a time; you cannot upload files with unsupported format, several files or directories. Time of file processing depends on file size and hardware features; it will be processed immediately after re-uploadind the same file because of caching

![Instruction](images/music%20source%20separation%20system.gif)

## Stems quality
According to the evaluate metrics (SDR, SIR, SAR) the system provides excellent vocal and good bass and drums stems, but lower other stems

![Metrics](images/metrics.png)

## Stack
\- Python + Flask  
\- JavaScript  
\- Demucs  

## Installation and running
git clone https://github.com/RomanKolin/MusicSourceSeparationSystem_python.git  
cd MusicSourceSeparationSystem_python  
docker compose up  
Then open your browser and go to http://127.0.0.1:5000
