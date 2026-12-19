
FROM jupyter/pyspark-notebook:spark-3.5.0

USER root

RUN pip install --no-cache-dir \
    pandas \
    numpy \
    sqlalchemy \
    psycopg2-binary \
    pyarrow \
    matplotlib \
    seaborn \
    plotly \
    openpyxl \
    python-dotenv

USER ${NB_UID}

WORKDIR /home/jovyan/work
