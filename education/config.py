import os

############### DEFAULT ###############
LOGFILE = os.getenv("LOGFILE", "/tmp/uvicorn.log")
LOGDIR = os.getenv("LOGDIR", "/tmp")
TMPDIR = os.getenv("TMPDIR", "/tmp")
############### DEFAULT ###############
IMAGEDIR = os.getenv("IMAGEDIR", "/tmp")
IMAGEURL = os.getenv("IMAGEURL", "https://img.aigcsst.com")
############### Baidu ###############
API_KEY = os.getenv("API_KEY", "d49zors8xR7eCKiULDBOp9aZ")
SECRET_KEY = os.getenv("SECRET_KEY", "GSdCFZGijUH0otwIY5PEd6iGdyFP9XnD")
############### MQTT ###############
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "homeassistant")
MQTT_PASSWORD = os.getenv(
    "MQTT_PASSWORD", "fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8"
)
MQTT_HOSTNAME = os.getenv("MQTT_HOSTNAME", "mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
############### Milvus Configuration ###############
MILVUS_HOST = os.getenv("MILVUS_HOST", "127.0.0.1")
MILVUS_PORT = int(os.getenv("MILVUS_PORT", "19530"))
VECTOR_DIMENSION = int(os.getenv("VECTOR_DIMENSION", "384"))
INDEX_FILE_SIZE = int(os.getenv("INDEX_FILE_SIZE", "1024"))
# IP, L2
METRIC_TYPE = os.getenv("METRIC_TYPE", "L2")
MILVUS_DISTANCE = os.getenv("MILVUS_DISTANCE", 25.00)
############### ChatGPT ###############
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
# CHATGPT_URL = os.getenv("CHATGPT_URL", "https://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@gpt.aigcsst.com/api/ask/cache_chatgpt")
CHATGPT_URL = os.getenv(
    "CHATGPT_URL",
    "http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@gpt.aigcsst.com:8080/ask/cache_chatgpt",
)
############### Redis ###############
REDIS_HOST = os.getenv("REDIS_HOST", "api.aigcsst.com")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = os.getenv("REDIS_DB", "0")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "0E8AAA08")
REDIS_EXPIRE = os.getenv("REDIS_EXPIRE", 60 * 60 * 24)
############### XFYun ###############
XFYUN_APPID = os.getenv("XFYUN_APPID", "c84e1ddb")
XFYUN_APIKEY = os.getenv("XFYUN_APIKEY", "7a1583c3190b83fe4d62573ee9cfbfc1")
XFYUN_APISECRET = os.getenv("XFYUN_APISECRET", "YzNmOTRhNmUwMzlhNmE3NTk4NmIxYmU2")
XFYUN_AIUITOKEN = os.getenv("XFYUN_AIUITOKEN", "9b508e3ceebc62ab")
############### MySQL Configuration ###############
MYSQL_URL = os.getenv(
    "MYSQL_URL",
    "mysql+pymysql://test:0N4yVWRUlE1vVGTfnaqsfnI5wHPw6Rvi@api.aigcsst.com:3306/test?charset=utf8",
)
# MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
# MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
# MYSQL_USER = os.getenv("MYSQL_USER", "root")
# MYSQL_PWD = os.getenv("MYSQL_PWD", "0FA8F23DB326")
# MYSQL_DB = os.getenv("MYSQL_DB", "test")
############### Baidu 敏感词 ###############
API_KEY = os.getenv("API_KEY", "d49zors8xR7eCKiULDBOp9aZ")
SECRET_KEY = os.getenv("SECRET_KEY", "GSdCFZGijUH0otwIY5PEd6iGdyFP9XnD")
