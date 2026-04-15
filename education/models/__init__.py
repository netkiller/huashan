from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import MYSQL_URL

# DB_URL = 'mysql+pymysql://{USERNAME}:{PASSWORD}@{PORT}/{DBNAME}'
# MYSQL_URL = "mysql+pymysql://test:0N4yVWRUlE1vVGTfnaqsfnI5wHPw6Rvi@api.aigcsst.com:3306/test?charset=utf8"
POOL_SIZE = 20
POOL_RECYCLE = 3600
POOL_TIMEOUT = 30
MAX_OVERFLOW = 2
CONNECT_TIMEOUT = 60


class Database:
    def __init__(self) -> None:
        self.connection_is_active = False
        self.engine = None

    def connection(self):
        if self.connection_is_active == False:
            connect_args = {"connect_timeout": CONNECT_TIMEOUT}
            try:
                self.engine = create_engine(
                    MYSQL_URL,
                    pool_size=POOL_SIZE,
                    pool_recycle=POOL_RECYCLE,
                    pool_timeout=POOL_TIMEOUT,
                    max_overflow=MAX_OVERFLOW,
                    connect_args=connect_args,
                    echo=False,
                )
                return self.engine
            except Exception as e:
                print("Error connecting to MySQL DB:", e)
        return self.engine

    def session(self):
        try:
            # Session = sessionmaker(autocommit=True, autoflush=True, bind=self.engine)
            Session = sessionmaker(bind=self.engine)
            session = Session()
            return session
        except Exception as e:
            print("Error getting DB session:", e)
            return None

    def slave(self):
        connect_args = {"connect_timeout": CONNECT_TIMEOUT}
        return create_engine(
            MYSQL_URL,
            pool_size=POOL_SIZE,
            pool_recycle=POOL_RECYCLE,
            pool_timeout=POOL_TIMEOUT,
            max_overflow=MAX_OVERFLOW,
            connect_args=connect_args,
        )


database = Database()
engine = database.connection()
# session = database.session()


def db():
    try:
        session = database.session()
        yield session
    finally:
        session.close()
