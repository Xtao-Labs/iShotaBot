from sqlmodel import Field, SQLModel


class ParseMode(SQLModel, table=True):
    __tablename__ = "parse_mode"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_general_ci"}

    chat_id: int = Field(primary_key=True)
    status_id: int = Field(default=0)
    timestamp: int = Field(default=0)
