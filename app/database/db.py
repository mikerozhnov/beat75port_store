from datetime import datetime, timedelta, timezone

from sqlalchemy import select, text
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


class UserBalance(Base):
    __tablename__ = "user_balances"

    telegram_id: Mapped[int] = mapped_column(primary_key=True)
    downloads_left: Mapped[int] = mapped_column(default=0)
    expires_at: Mapped[datetime | None] = mapped_column(nullable=True)


async def create_db():

    async with engine.begin() as conn:

        await conn.run_sync(
            Base.metadata.create_all
        )

        result = await conn.execute(
            text("PRAGMA table_info(user_balances)")
        )

        columns = {
            row[1]
            for row in result.fetchall()
        }

        if "expires_at" not in columns:

            await conn.execute(
                text(
                    "ALTER TABLE user_balances "
                    "ADD COLUMN expires_at DATETIME"
                )
            )


async def get_subscription(
    telegram_id: int
):

    async with Session() as session:

        result = await session.execute(
            select(UserBalance).where(
                UserBalance.telegram_id == telegram_id
            )
        )

        user = result.scalar_one_or_none()

        if user is None:
            return 0, None

        now = datetime.now(timezone.utc)

        if user.expires_at is not None:

            expires = user.expires_at

            if expires.tzinfo is None:
                expires = expires.replace(
                    tzinfo=timezone.utc
                )

            if expires <= now:

                user.downloads_left = 0
                await session.commit()

                return 0, expires

        return user.downloads_left, user.expires_at


async def get_downloads(
    telegram_id: int
) -> int:

    downloads, _ = await get_subscription(
        telegram_id
    )

    return downloads


async def set_downloads(
    telegram_id: int,
    amount: int,
    days: int = 30
):

    async with Session() as session:

        result = await session.execute(
            select(UserBalance).where(
                UserBalance.telegram_id == telegram_id
            )
        )

        user = result.scalar_one_or_none()

        expires_at = (
            datetime.now(timezone.utc)
            + timedelta(days=days)
        )

        if user is None:

            user = UserBalance(
                telegram_id=telegram_id,
                downloads_left=amount,
                expires_at=expires_at
            )

            session.add(user)

        else:

            user.downloads_left = amount
            user.expires_at = expires_at

        await session.commit()


async def consume_download(
    telegram_id: int
):

    async with Session() as session:

        result = await session.execute(
            select(UserBalance).where(
                UserBalance.telegram_id == telegram_id
            )
        )

        user = result.scalar_one_or_none()

        if user is None:
            return False, 0

        now = datetime.now(timezone.utc)

        if user.expires_at is not None:

            expires = user.expires_at

            if expires.tzinfo is None:
                expires = expires.replace(
                    tzinfo=timezone.utc
                )

            if expires <= now:

                user.downloads_left = 0
                await session.commit()

                return False, 0

        if user.downloads_left <= 0:
            return False, 0

        user.downloads_left -= 1

        remaining = user.downloads_left

        await session.commit()

        return True, remaining
