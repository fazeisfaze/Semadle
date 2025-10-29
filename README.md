# Installation and running
  ## Download the project
    Download it via [here](https://drive.google.com/drive/folders/15tDNacFb7tID9k4PdI9Of4p-37f8ruzi?usp=drive_link) 
```bash
cd Semandle
```

### Back-End
```bash
cd backend
pip install -r requirements . txt
uvicorn main : app -- reload
```

### Front-End
```bash
cd frontend
pip install -r requirements . txt
flet run -r
```
