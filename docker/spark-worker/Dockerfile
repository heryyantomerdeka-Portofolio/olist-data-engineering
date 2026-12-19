
FROM jupyter/pyspark-notebook:spark-3.5.0

USER root

RUN mkdir -p /tmp/spark-work \
    && chown -R jovyan:users /tmp/spark-work

ENV PYSPARK_PYTHON=/opt/conda/bin/python
ENV PYSPARK_DRIVER_PYTHON=/opt/conda/bin/python
ENV SPARK_WORKER_DIR=/tmp/spark-work

# Health check khusus Spark Worker, bukan Jupyter.
HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=3 \
    CMD bash -c 'pgrep -f "org.apache.spark.deploy.worker.Worker" >/dev/null || exit 1'

USER jovyan

CMD ["/usr/local/spark/bin/spark-class", "org.apache.spark.deploy.worker.Worker", "spark://spark-master:7077"]
