FROM python:3

WORKDIR /usr/src/app

RUN pip install --no-cache-dir scipy pillow

COPY . .

CMD [ "python", "./followthespiral3.py" ]