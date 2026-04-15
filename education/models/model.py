from sqlalchemy import (
    Column,
    PrimaryKeyConstraint,
    ForeignKey,
    String,
    Text,
    Integer,
    BigInteger,
    DateTime,
    Boolean,
    Date,
    Enum,
    Float,
)
from sqlalchemy.orm import DeclarativeBase, declarative_base
from sqlalchemy.sql.expression import text
from sqlalchemy import func
from models import Database
from datetime import datetime

Base = declarative_base()

# from sqlalchemy import MetaData
# class Base(DeclarativeBase):
#     metadata = MetaData(naming_convention={
#         "ix": 'ix_%(column_0_label)s',
#         "uq": "uq_%(table_name)s_%(column_0_name)s",
#         "ck": "ck_%(table_name)s_%(constraint_name)s",
#         "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
#         "pk": "pk_%(table_name)s"
#     })


class Android(Base):
    __tablename__ = "android"
    __table_args__ = {"comment": "安卓设备表"}
    android_id = Column(String(16), primary_key=True, comment="安卓设备ID")
    sn = Column(String(18), nullable=False, unique=True, comment="序列号")
    version = Column(String(16), nullable=False, unique=False, comment="软件版本")
    model = Column(String(16), nullable=False, unique=False, comment="产品型号")
    mac = Column(String(48), nullable=True, unique=True, comment="MAC地址")

    online = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="在线时间",
    )
    status = Column(
        Enum("Enable", "Disable"),
        nullable=False,
        server_default=text("'Enable'"),
        comment="设备状态，用于远程管理，例如家长可以禁用",
    )
    ctime = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="创建时间",
    )
    mtime = Column(
        DateTime,
        server_default=text("NULL ON UPDATE CURRENT_TIMESTAMP"),
        comment="更新时间",
    )


class Member(Base):
    __tablename__ = "member"
    __table_args__ = {"comment": "会员表"}
    id = Column(Integer, autoincrement=True, primary_key=True, comment="唯一ID")
    mobile = Column(String(11), nullable=False, comment="手机号码")
    nickname = Column(String(250), nullable=False, comment="昵称")
    avatar = Column(String(250), nullable=False, comment="头像")
    name = Column(String(8), nullable=False, comment="姓名")
    age = Column(Integer, nullable=False, comment="年龄")
    birthday = Column(Date, nullable=True, comment="生日")
    biography = Column(String(250), nullable=False, comment="自我介绍")
    ctime = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="创建时间",
    )
    mtime = Column(
        DateTime,
        server_default=text("NULL ON UPDATE CURRENT_TIMESTAMP"),
        comment="修改时间",
    )


class MemberHasAndroid(Base):
    __tablename__ = "member_has_android"
    __table_args__ = (
        PrimaryKeyConstraint("member_id", "android_id"),
        {"comment": "会员设备"},
    )
    member_id = Column(Integer, ForeignKey("member.id"), nullable=False, comment="安卓ID")
    android_id = Column(
        String(16), ForeignKey("android.android_id"), nullable=False, comment="安卓ID"
    )
    ctime = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="创建时间",
    )
    mtime = Column(
        DateTime,
        server_default=text("NULL ON UPDATE CURRENT_TIMESTAMP"),
        comment="修改时间",
    )


class Picture(Base):
    __tablename__ = "picture"
    __table_args__ = {"comment": "图片表"}
    id = Column(BigInteger, autoincrement=True, primary_key=True, comment="唯一ID")
    android_id = Column(String(16), nullable=False, comment="安卓设备ID")
    session = Column(String(36), nullable=False, unique=True, comment="回话ID")
    prompt = Column(String(250), nullable=False, comment="提示词")
    thumbnail = Column(String(250), nullable=True, comment="缩图")
    original = Column(String(250), nullable=True, comment="原始图片")
    image = Column(String(250), nullable=True, comment="裸眼3D图片")
    story = Column(Text, nullable=True, comment="故事")
    share = Column(Boolean, nullable=False, default=True, comment="共享")
    like = Column(Integer, nullable=False, default=0, comment="点赞数")
    favorites = Column(Integer, nullable=False, default=0, comment="收藏数")
    ctime = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="创建时间",
    )
    mtime = Column(
        DateTime,
        server_default=text("NULL ON UPDATE CURRENT_TIMESTAMP"),
        comment="修改时间",
    )


class PictureLike(Base):
    __tablename__ = "picture_like"
    __table_args__ = {"comment": "图片点赞表"}
    id = Column(BigInteger, autoincrement=True, primary_key=True, comment="唯一ID")
    android_id = Column(String(16), nullable=False, comment="安卓设备ID")
    picture_id = Column(
        BigInteger, ForeignKey("picture.id"), nullable=False, comment="图片ID"
    )
    ctime = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="创建时间",
    )


class PictureFavorites(Base):
    __tablename__ = "picture_favorites"
    __table_args__ = {"comment": "图片收藏夹"}
    id = Column(BigInteger, autoincrement=True, primary_key=True, comment="唯一ID")
    android_id = Column(String(16), nullable=False, comment="安卓设备ID")
    picture_id = Column(
        BigInteger, ForeignKey("picture.id"), nullable=False, comment="图片ID"
    )
    ctime = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="创建时间",
    )


class PictureBook(Base):
    __tablename__ = "picture_book"
    __table_args__ = {"comment": "电子绘本"}
    id = Column(Integer, autoincrement=True, primary_key=True, comment="主键")
    title = Column(String(50), nullable=False, comment="绘本名称")
    author = Column(String(50), nullable=False, comment="作者")
    cover = Column(String(250), nullable=False, comment="封面")
    description = Column(String(250), nullable=False, comment="描述")
    copyright = Column(String(250), nullable=False, comment="版权")
    isbn = Column(String(13), nullable=True, comment="ISBN 国际标准书号")
    publisher = Column(String(13), nullable=True, comment="出版社")
    editon = Column(String(13), nullable=True, comment="编辑")
    price = Column(Float, nullable=True, comment="售价 Null为免费")
    shelves = Column(
        Boolean,
        nullable=False,
        default=False,
        comment="上架销售，产品下架",
    )
    status = Column(
        Enum("Enable", "Disable"),
        nullable=False,
        server_default=text("'Enable'"),
        comment="设备状态，用于远程管理，例如家长可以禁用",
    )
    ctime = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="创建时间",
    )
    mtime = Column(
        DateTime,
        server_default=text("NULL ON UPDATE CURRENT_TIMESTAMP"),
        comment="更新时间",
    )


class PictureBookHasPicture(Base):
    __tablename__ = "picture_book_has_picture"
    __table_args__ = {"comment": "绘本内容页"}
    id = Column(BigInteger, autoincrement=True, primary_key=True, comment="主键")
    picture_book_id = Column(
        Integer,
        ForeignKey("picture_book.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="绘本ID",
    )
    picture_id = Column(
        BigInteger, ForeignKey("picture.id"), nullable=False, comment="图片ID"
    )
    ctime = Column(
        DateTime, nullable=False, server_default=text("now()"), comment="创建时间"
    )
    mtime = Column(
        DateTime,
        server_default=text("NULL ON UPDATE CURRENT_TIMESTAMP"),
        comment="更新时间",
    )


class Favorites(Base):
    __tablename__ = "favorites"
    __table_args__ = {"comment": "收藏"}
    id = Column(BigInteger, autoincrement=True, primary_key=True, comment="主键")
    member_id = Column(Integer, nullable=False)
    picture_id = Column(Integer, nullable=False)
    android_id = Column(String(50), nullable=False)
    picture_id = Column(Integer, nullable=False)
    ctime = Column(DateTime, nullable=False, default=datetime.now(), comment="创建时间")
    mtime = Column(DateTime, default=datetime.now(), comment="修改时间")


class Album(Base):
    __tablename__ = "album"
    __table_args__ = {"comment": "相册"}
    id = Column(BigInteger, autoincrement=True, primary_key=True, comment="主键")
    name = Column(String(50), nullable=False)
    cover = Column(String(50), nullable=False)
    member_id = Column(Integer, ForeignKey("member.id"), nullable=False, comment="会员ID")
    android_id = Column(String(16), nullable=False)
    picture_id = Column(String(50), nullable=False)

    image = Column(String(50), nullable=False)

    android_id = Column(String(16), nullable=False, comment="安卓ID")
    created_by = Column(Integer, nullable=False)
    created_at = Column(DateTime, nullable=False)
    create_time = Column(DateTime, default=datetime.now())


class Photograph(Base):
    __tablename__ = "photograph"
    __table_args__ = {"comment": "相片"}
    id = Column(BigInteger, autoincrement=True, primary_key=True)
    android_id = Column(String(50), nullable=False)
    thumbnail = Column(String(50), nullable=False)
    original = Column(String(50), nullable=False)
    image = Column(String(50), nullable=False)
    ctime = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    mtime = Column(DateTime, server_default=text("NULL ON UPDATE CURRENT_TIMESTAMP"))


# gallery favorites follow

database = Database()
engine = database.connection()
Base.metadata.create_all(bind=engine)
