#!/usr/bin/env python3
##################################################
import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
##################################################

import sys

try:
    sys.path.insert(0, ".")
    sys.path.insert(1, "/Users/neo/workspace/devops")
    sys.path.insert(2, "/Users/neo/Github/devops")
    sys.path.insert(3, "/srv/devops")
    from netkiller.docker import *
except ModuleNotFoundError as err:
    print("pip install netkiller-devops, %s" % (err))
    exit()


nginx = Services("nginx")
nginx.image("nginx:latest")
nginx.container_name("nginx")
nginx.restart("always")
# service.hostname('www.netkiller.cn')
# nginx.extra_hosts(extra_hosts)
# service.extra_hosts(['db.netkiller.cn:127.0.0.1','cache.netkiller.cn:127.0.0.1','api.netkiller.cn:127.0.0.1'])
nginx.volumes(
    [
        "/etc/letsencrypt:/etc/letsencrypt",
        "/opt/nginx/nginx.conf:/etc/nginx/nginx.conf",
        "/opt/nginx/ssl.conf:/etc/nginx/ssl.conf",
        "/opt/nginx/conf.d/:/etc/nginx/conf.d/",
        "/opt/nginx/html:/usr/share/nginx/html:ro",
        "/opt/log/nginx:/var/log/nginx",
        "/opt/nginx/image:/usr/share/nginx/image:ro",
        "/opt/nginx/audio:/usr/share/nginx/audio:ro",
        "/opt/nginx/dev:/usr/share/nginx/dev:ro"
    ]
)

nginx.environment(["TZ=Asia/Shanghai"])
nginx.ports(["80:80", "443:443"])
nginx.file(
    "/opt/nginx/nginx.conf",
    """
user  nginx;
worker_processes  auto;

error_log  /var/log/nginx/error.log notice;
pid        /var/run/nginx.pid;


events {
    worker_connections  4096;
}


http {
    include       /etc/nginx/mime.types;
    default_type  application/octet-stream;

    log_format  main  '$remote_addr - $remote_user [$time_local] "$request" '
                      '$status $body_bytes_sent "$http_referer" '
                      '"$http_user_agent" "$http_x_forwarded_for"';

    access_log  /var/log/nginx/access.log  main;

    sendfile        on;
    tcp_nopush      on;
    tcp_nodelay     on;

    keepalive_timeout  65;

    gzip  on;
    http2 on;           

    include /etc/nginx/conf.d/*.conf;
}
""",
)
nginx.file(
    "/opt/nginx/ssl.conf",
    """
    ssl_certificate /etc/letsencrypt/live/aigcsst.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/aigcsst.com/privkey.pem;
""",
)
nginx.file(
    "/opt/nginx/conf.d/default.conf",
    """
server {
    listen       80;
    listen       443 ssl;

    server_name  www.aigcsst.com;

    access_log  /var/log/nginx/www.aigcsst.com.access.log;
    error_log   /var/log/nginx/www.aigcsst.com.error.log;

    # RSA certificate
    ssl_certificate /etc/letsencrypt/live/aigcsst.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/aigcsst.com/privkey.pem;

    # include /etc/letsencrypt/options-ssl-nginx.conf; 

    # Redirect non-https traffic to https
    # if ($scheme != "https") {
    #     return 301 https://$host$request_uri;
    # }
#    error_page 497 https://$host$uri?$args;
#    if ($scheme = http) {
#            return 301 https://$server_name$request_uri;
#    }

    location / {
        root   /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
        index  index.html index.htm;
    }

    #error_page  404              /404.html;

    # redirect server error pages to the static page /50x.html
    #
    error_page   500 502 503 504  /50x.html;
    location = /50x.html {
        root   /usr/share/nginx/html;
    }

    # proxy the API to Python and Java listening on 127.0.0.1
    location /api/ {
        proxy_http_version 1.1;
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header REMOTE-HOST $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
        proxy_pass http://localhost:9889/;
    }
    
    # deny access to .htaccess files, if Apache's document root
    # concurs with nginx's one
    #
    #location ~ /\.ht {
    #    deny  all;
    #}
}
""",
)
nginx.file(
    "/opt/nginx/conf.d/image.conf",
    """
server {
    listen       80;
    listen       443 ssl;

    server_name  img.aigcsst.com;

    access_log  /var/log/nginx/img.aigcsst.com.access.log;
    error_log   /var/log/nginx/img.aigcsst.com.error.log;

    # RSA certificate
    ssl_certificate /etc/letsencrypt/live/aigcsst.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/aigcsst.com/privkey.pem;

    # include /etc/letsencrypt/options-ssl-nginx.conf; 

    error_page 497 https://$host$uri?$args;
    if ($scheme = http) {
            return 301 https://$server_name$request_uri;
    }

    location / {
        root   /usr/share/nginx/image;
        try_files $uri $uri/ /index.html;
        index  index.html index.htm;
        autoindex on;
    }

    #error_page  404              /404.html;

    # redirect server error pages to the static page /50x.html
    #
    error_page   500 502 503 504  /50x.html;
    location = /50x.html {
        root   /usr/share/nginx/html;
    }
    
    # deny access to .htaccess files, if Apache's document root
    # concurs with nginx's one
    #
    #location ~ /\.ht {
    #    deny  all;
    #}
}
""",
)
nginx.file(
    "/opt/nginx/conf.d/audio.conf",
    """
server {
    listen       80;
    listen       443 ssl;

    server_name  audio.aigcsst.com;

    access_log  /var/log/nginx/audio.aigcsst.com.access.log;
    error_log   /var/log/nginx/audio.aigcsst.com.error.log;

    # RSA certificate
    ssl_certificate /etc/letsencrypt/live/aigcsst.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/aigcsst.com/privkey.pem;

    # include /etc/letsencrypt/options-ssl-nginx.conf; 

    # error_page 497 https://$host$uri?$args;
    # if ($scheme = http) {
    #         return 301 https://$server_name$request_uri;
    # }

    location / {
        root   /usr/share/nginx/audio;
        try_files $uri $uri/ /index.html;
        index  index.html index.htm;
        autoindex on;
    }

    #error_page  404              /404.html;

    # redirect server error pages to the static page /50x.html
    #
    error_page   500 502 503 504  /50x.html;
    location = /50x.html {
        root   /usr/share/nginx/html;
    }
}
""",
)
nginx.file(
    "/opt/nginx/conf.d/admin.aigcsst.com.conf",
    """
server {
    listen       80;
    listen       443 ssl;

    server_name  admin.aigcsst.com;

    access_log  /var/log/nginx/admin.aigcsst.com.access.log;
    error_log   /var/log/nginx/admin.aigcsst.com.error.log;

    # RSA certificate
    ssl_certificate /etc/letsencrypt/live/aigcsst.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/aigcsst.com/privkey.pem;

    # include /etc/letsencrypt/options-ssl-nginx.conf; 
    error_page 497 https://$host$uri?$args;
    if ($scheme = http) {
        return 301 https://$server_name$request_uri;
    }

    location / {
        root   /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
        index  index.html index.htm;
    }

    #error_page  404              /404.html;

    # redirect server error pages to the static page /50x.html
    #
    error_page   500 502 503 504  /50x.html;
    location = /50x.html {
        root   /usr/share/nginx/html;
    }

    # proxy the API to Python and Java listening on 127.0.0.1
    location /api/ {
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header REMOTE-HOST $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
        proxy_pass http://admin:8080/;
    }
    # location /ws/ {
    #     proxy_set_header Upgrade $http_upgrade;
    #     proxy_set_header Connection "Upgrade";
    #     proxy_connect_timeout 30s;
    #     proxy_read_timeout 7200s;
    #     proxy_send_timeout 30s;
    #     proxy_pass http://admin:8080/;
    # }

    # deny access to .htaccess files, if Apache's document root
    # concurs with nginx's one
    #
    #location ~ /\.ht {
    #    deny  all;
    #}
}
""",
)
nginx.file(
    "/opt/nginx/conf.d/api.aigcsst.com.conf",
    """
server {
    listen       80;
    listen       443 ssl;

    server_name  api.aigcsst.com;

    access_log  /var/log/nginx/api.aigcsst.com.access.log;
    error_log   /var/log/nginx/api.aigcsst.com.error.log;

    # RSA certificate
    include /etc/nginx/ssl.conf;

    #error_page 497 https://$host$uri?$args;
    #if ($scheme = http) {
    #        return 301 https://$server_name$request_uri;
    #}

    location / {
        root   /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
        index  index.html index.htm;
    }

    #error_page  404              /404.html;

    # redirect server error pages to the static page /50x.html
    #
    error_page   500 502 503 504  /50x.html;
    location = /50x.html {
        root   /usr/share/nginx/html;
    }
    location /ai/ {
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header REMOTE-HOST $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
        proxy_pass http://172.26.67.168:8000/;
    }
    location /v1/ai/ {
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header REMOTE-HOST $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
        proxy_pass http://172.26.67.168:8000/;
    }
    location /wechat/ {
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header REMOTE-HOST $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
        proxy_pass http://116.205.247.124:8889/;
    }
    location /v1/education/ {
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header REMOTE-HOST $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
        proxy_pass http://education:8080/;
    }
    # location /ws/ {
    #     proxy_set_header Upgrade $http_upgrade;
    #     proxy_set_header Connection "Upgrade";
    #     proxy_connect_timeout 30s;
    #     proxy_read_timeout 7200s;
    #     proxy_send_timeout 30s;
    #     proxy_pass http://admin;
    # }

    location ~ /docs {
       deny  all;
    }
}
""",
)

nginx.file(
    "/opt/nginx/conf.d/ai.aigcsst.com.conf",
    """
server {
    listen       80;
    listen       443 ssl;

    server_name  ai.aigcsst.com;

    access_log  /dev/stdout;
    error_log   /dev/stdout;

    # RSA certificate
    include /etc/nginx/ssl.conf;

    location / {
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header REMOTE-HOST $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
        proxy_pass http://gpt.aigcsst.cn/;
    }
    location /gpt/ {
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header REMOTE-HOST $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
        proxy_pass http://gpt.aigcsst.cn:8080/;
    }
    location /sd/ {
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
        # proxy_pass http://region-8.autodl.pro:39446/;
        proxy_pass http://region-8.autodl.pro:20771/;
    }
}
""",
)

nginx.file(
    "/opt/nginx/conf.d/dev.aigcsst.com.conf",
    """
server {
    listen       80;
    listen       443 ssl;

    server_name  dev.aigcsst.com;

    access_log  /dev/stdout;
    error_log   /dev/stdout;

    # RSA certificate
    include /etc/nginx/ssl.conf;

    # Redirect non-https traffic to https
    # if ($scheme != "https") {
    #     return 301 https://$host$request_uri;
    # }
#    error_page 497 https://$host$uri?$args;
#    if ($scheme = http) {
#            return 301 https://$server_name$request_uri;
#    }

    location / {
        root   /usr/share/nginx/dev;
        try_files $uri $uri/ /index.html;
        index  index.html index.htm;
    }

    #error_page  404              /404.html;

    # redirect server error pages to the static page /50x.html
    #
    error_page   500 502 503 504  /50x.html;
    location = /50x.html {
        root   /usr/share/nginx/html;
    }

    # # proxy the API to Python and Java listening on 127.0.0.1
    # location /api/ {
    #     proxy_http_version 1.1;
    #     proxy_set_header Host $http_host;
    #     proxy_set_header X-Real-IP $remote_addr;
    #     proxy_set_header REMOTE-HOST $remote_addr;
    #     proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    #     proxy_connect_timeout 120;
    #     proxy_send_timeout 120;
    #     proxy_read_timeout 120;
    #     proxy_pass http://localhost:9889/;
    # }
    
    #location ~ /\.ht {
    #    deny  all;
    #}
}
""",
)

etcd = Services("etcd")
etcd.container_name("milvus-etcd")
etcd.image("quay.io/coreos/etcd:v3.5.9")
etcd.restart("unless-stopped")
# etcd.hostname('www.netkiller.cn')
# etcd.extra_hosts(extra_hosts)
# etcd.extra_hosts(['db.netkiller.cn:127.0.0.1','cache.netkiller.cn:127.0.0.1','api.netkiller.cn:127.0.0.1'])
etcd.environment(
    [
        "ETCD_AUTO_COMPACTION_MODE=revision",
        "ETCD_AUTO_COMPACTION_RETENTION=1000",
        "ETCD_QUOTA_BACKEND_BYTES=4294967296",
        "ETCD_SNAPSHOT_COUNT=50000",
    ]
)
# etcd.ports(["2379:2379"])
etcd.volumes(["/opt/milvus/volumes/etcd:/etcd"])
etcd.command(
    [
        "etcd",
        "-advertise-client-urls=http://127.0.0.1:2379",
        "-listen-client-urls http://0.0.0.0:2379",
        "--data-dir /etcd",
    ]
)
etcd.healthcheck(
    {
        "test": ["CMD", "curl", "-f", "http://localhost:2379/health"],
        "interval": "30s",
        "timeout": "20s",
        "retries": 3,
    }
)

minio = Services("minio")
minio.container_name("milvus-minio")
minio.image("minio/minio:RELEASE.2023-07-21T21-12-44Z")
minio.restart("unless-stopped")
# service.hostname('www.netkiller.cn')
# nginx.extra_hosts(extra_hosts)
# service.extra_hosts(['db.netkiller.cn:127.0.0.1','cache.netkiller.cn:127.0.0.1','api.netkiller.cn:127.0.0.1'])
minio.environment({"MINIO_ACCESS_KEY": "minioadmin", "MINIO_SECRET_KEY": "minioadmin"})
# minio.ports(["9000:9000"])
minio.volumes(["/opt/milvus/volumes/minio:/minio_data"])
minio.command("minio server /minio_data")
minio.healthcheck(
    {
        "test": ["CMD", "curl", "-f", "http://localhost:9000/minio/health/live"],
        "interval": "30s",
        "timeout": "20s",
        "retries": 3,
    }
)

milvus = Services("milvus")
milvus.container_name("milvus-standalone")
milvus.image("milvusdb/milvus:v2.3.5")
milvus.restart("unless-stopped")
# service.hostname('www.netkiller.cn')
# nginx.extra_hosts(extra_hosts)
# service.extra_hosts(['db.netkiller.cn:127.0.0.1','cache.netkiller.cn:127.0.0.1','api.netkiller.cn:127.0.0.1'])
milvus.environment({"ETCD_ENDPOINTS": "etcd:2379", "MINIO_ADDRESS": "minio:9000"})
milvus.volumes(
    ["/opt/milvus/volumes/milvus:/var/lib/milvus"]
)  # "/opt/milvus/milvus.yaml:/milvus/configs/milvus.yaml"
milvus.ports(["19530:19530", "9091:9091"])
milvus.command(["milvus", "run", "standalone"])
milvus.healthcheck(
    {
        "test": ["CMD", "curl", "-f", "http://localhost:9091/healthz"],
        "interval": "30s",
        "start_period": "90s",
        "timeout": "20s",
        "retries": 3,
    }
)
milvus.depends_on(["etcd", "minio"])

insight = Services("milvus-insight")
insight.container_name("milvus-insight")
insight.image("milvusdb/milvus-insight:latest")
insight.restart("unless-stopped")
# nginx.extra_hosts(extra_hosts)
insight.environment(
    ["HOST_URL=http://47.106.164.129:3000", "MILVUS_URL=milvus-standalone:19530"]
)
insight.volumes(["/opt/milvus/volumes/milvus:/var/lib/milvus"])
insight.ports(["3000:3000"])
insight.depends_on(["milvus"])

redis = Services("redis")
redis.container_name("redis")
redis.image("redis:latest")
redis.restart("unless-stopped")
redis.sysctls({"net.core.somaxconn": "511"})
redis.ports(["6379:6379"])
redis.volumes(["/opt/redis:/data"])
redis.command(
    [
        "redis-server",
        "--appendonly yes",
        "--requirepass 0E8AAA08",
        "--stop-writes-on-bgsave-error no",
    ]
)

mysql = Services("mysql")
mysql.image("mysql:latest")
mysql.container_name("mysql")
mysql.restart("unless-stopped")
# mysql.extra_hosts(extra_hosts)
mysql.environment(
    {
        "TZ": "Asia/Shanghai",
        "MYSQL_ROOT_PASSWORD": "0N4yVWRUlE1vVGTfnaqsfnI5wHPw6Rvi",
        "MYSQL_DATABASE": "test",
        "MYSQL_USER": "test",
        "MYSQL_PASSWORD": "0N4yVWRUlE1vVGTfnaqsfnI5wHPw6Rvi",
    }
)
mysql.ports(["3306:3306"])
mysql.volumes(["/opt/mysql:/var/lib/mysql", "/var/run/mysqld:/var/run/mysqld"])
# mysql.volumes(["/var/lib/mysql:/var/lib/mysql"])
mysql.command(
    [
        "--character-set-server=utf8mb4",
        "--collation-server=utf8mb4_general_ci",
        "--explicit_defaults_for_timestamp=true",
        "--lower_case_table_names=1",
        "--max_allowed_packet=128M",
        "--host_cache_size=0",
        "--max_connections=2000"
    ]
)
# '--sql-mode="STRICT_TRANS_TABLES,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO"',

traccar = Services("traccar")
traccar.container_name("traccar")
traccar.image("traccar/traccar:latest")
traccar.restart("unless-stopped")
traccar.environment({"TZ": "Asia/Shanghai"})
traccar.ports(["5055:5055", "8082:8082"])
traccar.file(
    "/opt/traccar/traccar.xml",
    """<?xml version='1.0' encoding='UTF-8'?>

<!DOCTYPE properties SYSTEM 'http://java.sun.com/dtd/properties.dtd'>

<properties>

    <entry key='config.default'>./conf/default.xml</entry>

    <!--

    This is the main configuration file. All your configuration parameters should be placed in this file.

    Default configuration parameters are located in the "default.xml" file. You should not modify it to avoid issues
    with upgrading to a new version. Parameters in the main config file override values in the default file. Do not
    remove "config.default" parameter from this file unless you know what you are doing.

    For list of available parameters see following page: https://www.traccar.org/configuration-file/

    -->

    <entry key='database.driver'>org.h2.Driver</entry>
    <entry key='database.url'>jdbc:h2:./data/database</entry>
    <entry key='database.user'>sa</entry>
    <entry key='database.password'></entry>

</properties>
""",
)
traccar.volumes(
    [
        "/opt/traccar/logs:/opt/traccar/logs:rw",
        # "/opt/traccar/traccar.xml:/opt/traccar/conf/traccar.xml:ro",
        "/opt/traccar/templates:/opt/traccar/templates/short",
    ]
)

mosquitto = Services("mosquitto")
mosquitto.container_name("mosquitto")
mosquitto.image("eclipse-mosquitto:latest")
mosquitto.restart("unless-stopped")
mosquitto.environment({"TZ": "Asia/Shanghai"})
mosquitto.volumes(
    [
        "/opt/mosquitto/mosquitto.conf:/mosquitto/config/mosquitto.conf",
        "/opt/mosquitto/pwfile:/mosquitto/config/pwfile",
        "/opt/mosquitto/data:/mosquitto/data:rw",
        "/opt/mosquitto/log:/mosquitto/log",
    ]
)
mosquitto.ports(["1883:1883"])
mosquitto.file(
    "/opt/mosquitto/mosquitto.conf",
    """
listener 1883 0.0.0.0
allow_anonymous false
password_file /mosquitto/config/pwfile

persistence true
persistence_location /mosquitto/data/
log_dest file /mosquitto/log/mosquitto.log
    """,
)
mosquitto.file(
    "/opt/mosquitto/pwfile",
    "homeassistant:$7$101$IMro79VnAHyNULnk$nZ8NbIDdl4Fq31t7inPmTWLR90XqtCT5Bn82JeVVht+Pg/MB7woy+rH7pb3lZALJsWFf8rm+zFVN5mNYcJmMRQ==",
)

admin = Services("admin")
# admin.build(dockerfile)
admin.container_name("admin")
admin.image("openjdk:8")
admin.restart("unless-stopped")
admin.environment({"TZ": "Asia/Shanghai", "JAVA_OPTS": "-Xms1024m -Xmx2048m"})
admin.volumes(["/opt/admin/:/app"])
admin.ports(["8080:8080"])
admin.entrypoint("java -jar /app/admin.jar")
admin.command(
    ["--server.port=8080", "--logging.file.name=/app/spring.log"]
)  # "--spring.profiles.active=dev",
admin.working_dir("/app")

dockerfile = Dockerfile()
# dockerfile.label({'org.opencontainers.image.authors':'netkiller'})
dockerfile.image("python:latest")
# dockerfile.env({"ROCKETMQ_VERSION": "4.9.2", "ROCKETMQ_HOME": "/srv/rocketmq", "PATH": "${ROCKETMQ_HOME}/bin:$PATH"})
# dockerfile.arg({"user": "rocketmq", "group": "nogroup"})
dockerfile.copy("milvus/*.py", "/srv")
dockerfile.copy("milvus/requirements.txt", "/srv")
dockerfile.run("python -m pip install --upgrade pip")
# dockerfile.run("--mount=type=cache,mode=0755,target=/root/.cache --mount=type=cache,target=/usr/local/lib/python3.11/site-packages pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r /srv/requirements.txt")
dockerfile.volume(["/usr/local/lib/python3.11/site-packages"])
dockerfile.expose(["8000"])
dockerfile.workdir("/srv")
dockerfile.entrypoint("python /srv/main.py")
# dockerfile.cmd("")

vector = Services("vector")
vector.build(dockerfile)
vector.container_name("vector")
vector.image("vector:latest")
vector.restart("unless-stopped")
vector.environment({"TZ": "Asia/Shanghai"})
vector.volumes(["/usr/local/lib/python3.11:/usr/local/lib/python3.11"])
# vector.volumes(["/usr/local/lib/python3.11/site-packages:/usr/local/lib/python3.11/site-packages", "/usr/local/lib64/python3.11/site-packages:/usr/local/lib64/python3.11/site-packages"])
vector.ports(["8001:8000"])
# vector.file("", "")

dockerfile = Dockerfile()
dockerfile.image("python:3.11")
dockerfile.copy("education/*.py", "/srv")
dockerfile.copy("education/models", "/srv/models")
dockerfile.copy("education/routers", "/srv/routers")
dockerfile.copy("education/services", "/srv/services")
dockerfile.copy("education/requirements.txt", "/srv")
dockerfile.run(
    "python -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple"
)
dockerfile.run(
    "--mount=type=cache,mode=0755,target=/root/.cache pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r /srv/requirements.txt"
)
# dockerfile.volume(["/usr/local/lib/python3.11/site-packages"])
dockerfile.expose(["8080"])
dockerfile.workdir("/srv")
dockerfile.run("mkdir -p /data")
# dockerfile.entrypoint("python /srv/app.py")
dockerfile.cmd("python /srv/app.py")

education = Services("education")
education.build(dockerfile)
education.container_name("education")
education.image("education:latest")
education.restart("unless-stopped")
education.environment(
    {
        "TZ": "Asia/Shanghai",
        "MYSQL_URL": "mysql+pymysql://root:0N4yVWRUlE1vVGTfnaqsfnI5wHPw6Rvi@mysql:3306/album?charset=utf8",
        "MQTT_HOSTNAME": "mosquitto",
        "OPENAI_API_KEY": OPENAI_API_KEY,
        "REDIS_HOST": "redis",
        "IMAGEDIR": "/data",
    }
)
education.volumes(["/opt/education/:/tmp", "/opt/nginx/image:/data"])
# vector.volumes(["/usr/local/lib/python3.11/site-packages:/usr/local/lib/python3.11/site-packages", "/usr/local/lib64/python3.11/site-packages:/usr/local/lib64/python3.11/site-packages"])
# vector.ports(["8001:8000"])
# vector.file("", "")


# networks = Networks("milvus")
# networks.default("milvus")

# dockerfile = Dockerfile()
# # dockerfile.label({'org.opencontainers.image.authors':'netkiller'})
# dockerfile.image("python:latest")
# # dockerfile.env({"ROCKETMQ_VERSION": "4.9.2", "ROCKETMQ_HOME": "/srv/rocketmq", "PATH": "${ROCKETMQ_HOME}/bin:$PATH"})
# # dockerfile.arg({"user": "rocketmq", "group": "nogroup"})
# dockerfile.copy("app.py", "/srv")
# dockerfile.copy("milvus/requirements.txt", "/srv")
# dockerfile.run("python -m pip install --upgrade pip")
# # dockerfile.run("--mount=type=cache,mode=0755,target=/root/.cache --mount=type=cache,target=/usr/local/lib/python3.11/site-packages pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r /srv/requirements.txt")
# dockerfile.volume(["/usr/local/lib/python3.11/site-packages"])
# dockerfile.expose(["8000"])
# dockerfile.workdir("/srv")
# dockerfile.entrypoint("python /srv/main.py")
# # dockerfile.cmd("")

chatgptapi = Services("chatgpt")
chatgptapi.container_name("chatgpt")
chatgptapi.image("netkiller/chatgpt:latest")
chatgptapi.restart("unless-stopped")
chatgptapi.environment(
    [
        "HTTP_USERNAME=admin",
        "HTTP_PASSWORD=uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha",
        "OPENAI_API_KEY=" + OPENAI_API_KEY,
        "REDIS_HOST=redis",
        "REDIS_PASSWORD=0E8AAA08",
        "MQTT_HOSTNAME=dev.aigcsst.cn",
        "MQTT_USERNAME=homeassistant",
        "MQTT_PASSWORD=fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8",
    ]
)
# chatgpt.volumes([])
chatgptapi.ports(["0.0.0.0:8080:8080"])
chatgptapi.depends_on(["redis"])
chatgptapi.working_dir("/srv/")

chatgptipv6 = Services("chatgpt-ipv6")
chatgptipv6.container_name("chatgpt-ipv6")
chatgptipv6.image("netkiller/chatgpt:latest")
chatgptipv6.restart("unless-stopped")
chatgptipv6.environment(
    [
        "HTTP_USERNAME=admin",
        "HTTP_PASSWORD=uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha",
        "OPENAI_API_KEY=" + OPENAI_API_KEY,
        "REDIS_HOST=127.0.0.1",
        "REDIS_PASSWORD=0E8AAA08",
    ]
)
# chatgpt.volumes([])
chatgptipv6.ports([":::8080:8080"])
chatgptipv6.depends_on(["redis"])
chatgptipv6.entrypoint("uvicorn main:app")
chatgptipv6.command(["--host '::'", "--port 8080"])
chatgptipv6.working_dir("/srv/")
chatgptipv6.network_mode("host")

chatgptui = Services("chatgpt-web")
chatgptui.container_name("chatgpt-web")
chatgptui.image("yidadaa/chatgpt-next-web:latest")
chatgptui.restart("unless-stopped")
chatgptui.environment(
    [
        "OPENAI_API_KEY=" + OPENAI_API_KEY,
        "CODE=sante.com.cn",
    ]
)
# chatgptui.volumes([])
chatgptui.ports(["80:3000"])

development = Composes("development")
development.version("3.9")
development.services(nginx)
development.services(etcd)
development.services(minio)
development.services(milvus)
development.services(insight)
development.services(redis)
development.services(mysql)
development.services(traccar)
development.services(mosquitto)
development.services(admin)
# development.services(vector)
development.services(education)
chatgpt = Composes("gpt")
# chatgpt.services(nginx)
chatgpt.services(redis)
chatgpt.services(chatgptapi)
chatgpt.services(chatgptui)
chatgpt.services(chatgptipv6)

if __name__ == "__main__":
    try:
        docker = Docker()
        docker.none()
        # docker.env({'DOCKER_HOST':'ssh://root@192.168.30.13','COMPOSE_PROJECT_NAME':'experiment'})
        docker.sysctl({"vm.overcommit_memory": "1"})
        docker.environment(development)
        # docker.environment(production)
        docker.environment(chatgpt)
        docker.main()
    except KeyboardInterrupt:
        print("Crtl+C Pressed. Shutting down.")
