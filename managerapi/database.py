import sqlalchemy
import databases
from managerapi.config import config

metadata = sqlalchemy.MetaData()

database = databases.Database(config.DATABASE_URL, force_rollback=config.DB_FORCE_ROLL_BACK)




task_table = sqlalchemy.Table(
    'tasks',
    metadata,
    sqlalchemy.Column('id', sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column('title', sqlalchemy.String(200), nullable=False),
    sqlalchemy.Column('description', sqlalchemy.Text, nullable=True),
    sqlalchemy.Column('completed', sqlalchemy.Boolean, default=False),    
    sqlalchemy.Column('due_date', sqlalchemy.DateTime(timezone=True), nullable=True),
    sqlalchemy.Column('created_at', sqlalchemy.DateTime(timezone=True), server_default=sqlalchemy.func.now()),
    sqlalchemy.Column('updated_at', sqlalchemy.DateTime(timezone=True), onupdate=sqlalchemy.func.now()),
)

engine = sqlalchemy.create_engine(config.DATABASE_URL, connect_args={'check_same_thread':False})
metadata.create_all(engine)