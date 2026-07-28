from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


engine = create_async_engine(
    "sqlite+aiosqlite:///beat75port.db"
)

Session = async_sessionmaker(engine)


class Base(DeclarativeBase):
    pass


class Track(Base):
    __tablename__ = "tracks"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    file_id: Mapped[str]
    price: Mapped[int]


async def create_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
