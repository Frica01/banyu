FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backup.py main.py activities.py combat.py adventure.py life.py town.py exploration.py party.py navigation.py atmosphere.py companionship.py homecoming.py dates57.py collections58.py together59.py house60.py decor60.py yard60.py appearance60.py pets60.py hearth60.py memories60.py story_rebirth.py coastfarm.py region_journey.py wildjourney.py prosperity.py .
COPY static static
COPY downloads downloads
ENV GAME_DB=/data/world.db
EXPOSE 8000
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000","--ws-max-size","65536"]
