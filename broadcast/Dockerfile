FROM python:3.11

WORKDIR /srv

COPY app.py /srv
COPY requirements.txt /srv
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r /srv/requirements.txt

CMD ["python", "/srv/app.py"]
