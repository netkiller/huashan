# syntax=docker/dockerfile:1.2
FROM python:3.11

WORKDIR /srv

COPY . /srv

# RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r /srv/requirements.txt
RUN --mount=type=cache,mode=0755,target=/root/.cache pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r /srv/requirements.txt

EXPOSE 8000

CMD python main.py