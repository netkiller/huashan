# 向量数据库

## 安装

## 开发环境安装

```

docker@debian:~$ sudo python3 -m venv /srv/python
root@debian:~# update-alternatives --install /usr/bin/python python /srv/python/bin/python 1
docker@debian:~$ sudo /srv/python/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple netkiller-devops
docker@debian:~$ sudo /srv/python/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r /srv/huashan/milvus/requirements.txt
docker@debian:~$ sudo /srv/python/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r huashan/milvus/requirements.txt
```

## Service 安装

```
dnf config-manager --add-repo=https://download.docker.com/linux/centos/docker-ce.repo
dnf install -y docker-ce docker-compose-plugin
systemctl enable docker
systemctl start docker

GID=$(egrep -o 'docker:x:([0-9]+)' /etc/group | egrep -o '([0-9]+)')
adduser -u ${GID} -g ${GID} -G wheel -c "Container Administrator" docker

cat > /etc/sudoers.d/docker <<-EOF
docker    ALL=(ALL)    NOPASSWD: ALL   
EOF

dnf install git -y
git config pull.rebase true
git clone git@gitee.com:netkiller/huashan.git /srv/huashan/

dnf install -y python3.11 python3.11-pip
alternatives --install /usr/bin/python python /usr/bin/python3.11 1
mv /usr/bin/pip{,.backup}
alternatives --install /usr/bin/pip pip /usr/bin/pip3.11 1

pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r /srv/huashan/milvus/requirements.txt

mkdir -p /var/log/huashan

cat << EOF > /etc/default/vector
LOGFILE=/var/log/huashan/uvicorn.log
EOF

cp /srv/huashan/milvus/*.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable vector.service
systemctl restart vector.service
systemctl status vector.service
```

## 运行环境安装

```
docker run --name redis \
--restart=unless-stopped \
-v /var/lib/redis:/data \
-p 6379:6379 -d redis:latest redis-server --appendonly yes

cat << EOF > .env
DOCKER_VOLUME_DIRECTORY=/opt/milvus
EOF

docker-compose --env-file .env up

```

应用安装

```


/opt/homebrew/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

pkill -f 'python3 /srv/huashan/milvus/main.py' && python3 /srv/huashan/milvus/main.py 


```

## uvicorn

```
uvicorn main:app --reload

root@debian:/srv/huashan# /srv/python/bin/uvicorn main:app --host 0.0.0.0 --workers 2 --reload --app-dir=/srv/huashan/milvus

/srv/python/bin/uvicorn main:app --host 0.0.0.0 --app-dir=/home/docker/huashan/milvus
```

## Docker

```
docker rmi -f netkiller/milvus:1.0.0
docker build --tag netkiller/milvus:1.0.0 .

docker rm -f milvus
docker run --name milvus --restart=unless-stopped -d --network host \
-e MILVUS_HOST=47.100.253.187 \
netkiller/milvus:1.0.0
docker logs -f milvus

docker run --entrypoint bash -it vector:latest

docker run --name vector \
-v /var/lib/redis:/data \
vector:latest

```

## Test

curl -X 'POST' <http://8.219.81.4:8000/vector_chatgpt_search> \
  -H 'accept: text/plain' \
  -d 'test'
