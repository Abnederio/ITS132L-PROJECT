from sqlalchemy import create_engine
import pandas as pd

# PostgreSQL credentials
user = 'postgres'
password = 'gatling345ogrut'
host = 'localhost'
port = 5432
database = 'youtube_dw'

# SQLAlchemy engine
engine = create_engine(f'postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}')

# --------- Load and upload: FACT TABLE ---------
fact_path = 'fact_table_with_sentiments.csv'
fact_df = pd.read_csv(fact_path)

fact_df.to_sql(
    name='fact_table',
    con=engine,
    if_exists='replace',
    index=False,
    method='multi',
    chunksize=1000
)

# --------- Load and upload: DATE DIMENSION ---------
date_path = 'date_dim.csv'
date_df = pd.read_csv(date_path)

date_df.to_sql(
    name='date_dim',
    con=engine,
    if_exists='replace',
    index=False,
    method='multi',
    chunksize=1000
)

# --------- Load and upload: VIDEO DETAILS DIMENSION ---------
video_path = 'video_details_dim.csv'
video_df = pd.read_csv(video_path)

video_df.to_sql(
    name='video_details_dim',
    con=engine,
    if_exists='replace',
    index=False,
    method='multi',
    chunksize=1000
)

print("✅ All tables successfully imported to PostgreSQL.")
